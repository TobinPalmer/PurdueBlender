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


def aggregate(name, matrix, scale=70.0):
    """r04: exposed-aggregate concrete (D-tower stairwell walls, review_r03 item 8): per-pebble random tones from a
    Voronoi cell colour multiplied into the matrix colour, with a pebble bump [E: study2016 pp. 159, 188; Est: scale]."""
    m, nt, out = _mat(name)
    b = _bsdf(nt, matrix, 0.92)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    grey = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(vo.outputs["Color"], grey.inputs[0])
    stones = nt.nodes.new("ShaderNodeValToRGB")
    stones.color_ramp.elements[0].color = (0.33, 0.31, 0.28, 1.0)
    stones.color_ramp.elements[1].color = (0.59, 0.56, 0.51, 1.0)
    nt.links.new(grey.outputs[0], stones.inputs["Fac"])
    nt.links.new(stones.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.invert = True
    bp.inputs["Strength"].default_value = 0.35
    bp.inputs["Distance"].default_value = 0.004
    nt.links.new(vo.outputs["Distance"], bp.inputs["Height"])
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
    bp.inputs["Strength"].default_value = 0.21
    bp.inputs["Distance"].default_value = 0.005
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


def striped_carpet(name):
    """Alternate the grain direction on 0.50 m quarter-turned carpet tiles."""
    _, nt, out = _mat(name)
    uv = nt.nodes.new("ShaderNodeTexCoord").outputs["UV"]
    tile = nt.nodes.new("ShaderNodeTexChecker")
    tile.inputs["Scale"].default_value = 2.0
    nt.links.new(uv, tile.inputs["Vector"])
    grain = []
    for direction in ("X", "Y"):
        stripes = nt.nodes.new("ShaderNodeTexWave")
        stripes.bands_direction = direction
        stripes.inputs["Scale"].default_value = 15.0
        stripes.inputs["Distortion"].default_value = 0.55
        nt.links.new(uv, stripes.inputs["Vector"])
        grain.append(stripes.outputs["Fac"])
    rotate = nt.nodes.new("ShaderNodeMix")
    nt.links.new(tile.outputs["Fac"], rotate.inputs[0])
    for i, socket in enumerate(grain, 2):
        nt.links.new(socket, rotate.inputs[i])
    colors = nt.nodes.new("ShaderNodeValToRGB")
    colors.color_ramp.elements[0].color = (0.23, 0.17, 0.11, 1.0)
    colors.color_ramp.elements[1].color = (0.33, 0.25, 0.17, 1.0)
    nt.links.new(rotate.outputs[0], colors.inputs["Fac"])
    bsdf = _bsdf(nt, (0.28, 0.21, 0.14), 0.96)
    nt.links.new(colors.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs[0], out.inputs[0])


def pool_liner(name):
    _, nt, out = _mat(name)
    uv = nt.nodes.new("ShaderNodeTexCoord").outputs["UV"]
    mosaic = nt.nodes.new("ShaderNodeTexVoronoi")
    mosaic.inputs["Scale"].default_value = 75.0
    nt.links.new(uv, mosaic.inputs["Vector"])
    grey = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(mosaic.outputs["Color"], grey.inputs[0])
    tints = nt.nodes.new("ShaderNodeValToRGB")
    tints.color_ramp.elements[0].color = (0.041, 0.19, 0.37, 1)
    tints.color_ramp.elements[1].color = (0.60, 0.75, 0.84, 1)
    tints.color_ramp.elements.new(0.55).color = (0.18, 0.40, 0.67, 1)
    nt.links.new(grey.outputs[0], tints.inputs[0])
    shader = _bsdf(nt, (0.18, 0.40, 0.67), 0.48)
    nt.links.new(tints.outputs[0], shader.inputs["Base Color"])
    nt.links.new(shader.outputs[0], out.inputs[0])


def make_materials():
    # r03 (~23:15Z): Blender's brick texture puts a mortar band of "Mortar Size" on EACH side of a brick, so the joint is
    # 2 x msize. The old 0.012 gave 24 mm joints (43 % mortar) and r02 rendered the brick mauve-grey (lit S face sRGB
    # 123,105,99, hue 13 deg, sat 0.19). 0.0048 gives a 9.6 mm (3/8 in) joint on the 203 x 67.7 mm modular grid; the
    # orange-red colours are fitted to archives_166 (brick hue 20-21 deg, sat 0.34-0.39, linear ratio 1:0.55:0.38).
    brick_like("POTR_SP_Brick_RedBrown", (0.31, 0.125, 0.062), (0.26, 0.103, 0.052), (0.38, 0.36, 0.32), 0.203, 0.0677, 0.0048, 0.85)
    precast("POTR_SP_Precast_Cream", (0.61, 0.53, 0.40))
    plain("POTR_SP_Brick_Course_Mortar", (0.42, 0.37, 0.30), 0.95)
    precast("POTR_SP_Precast_Coping", (0.56, 0.53, 0.45))
    glass("POTR_SP_Glass_Window")
    glass("POTR_SP_Glass_Storefront", (0.50, 0.53, 0.53), 0.25, 0.6)
    plain("POTR_SP_Frame_DarkBronze", (0.035, 0.028, 0.022), 0.4, 0.6)
    plain("POTR_SP_Roof_Membrane", (0.42, 0.42, 0.41), 0.9, 0, 0.3, 0.5)
    # r04: brighter red (review_r03 item 6; E: streetview_northwest_loading_2017, study_2016_loading_dock)
    brick_like("POTR_SP_RedMetal_StandingSeam", (0.52, 0.035, 0.035), (0.52, 0.035, 0.035), (0.32, 0.022, 0.022), 100.0, 0.40, 0.02, 0.45, 0.0, 0.3, 0.3)
    plain("POTR_SP_Concrete", (0.45, 0.44, 0.41), 0.9, 0, 0.25, 3)
    plain("POTR_SP_Concrete_Foundation", (0.33, 0.32, 0.30), 0.95, 0, 0.3, 3)
    plain("POTR_SP_Bollard_Yellow", (0.80, 0.55, 0.02), 0.45)
    plain("POTR_SP_Rail_Metal", (0.10, 0.10, 0.11), 0.4, 0.8)
    plain("POTR_SP_Equipment", (0.50, 0.52, 0.53), 0.5, 0.4)
    plain("POTR_SP_AC_Unit_White", (0.72, 0.72, 0.69), 0.45, 0.1)  # r02: north-face window AC units (2017 photos)
    plain("POTR_SP_AC_Unit_Grille", (0.36, 0.37, 0.37), 0.6, 0.3)
    plain("POTR_SP_Planting", (0.05, 0.10, 0.035), 0.9, 0, 0.5, 6)
    plain("POTR_SP_Mulch", (0.07, 0.045, 0.03), 1.0)
    plain("POTR_SP_Interior_Wall", (0.66, 0.64, 0.58), 0.9)
    terrazzo("POTR_SP_Interior_Terrazzo")
    checker("POTR_SP_Interior_VCT", (0.55, 0.54, 0.50), (0.50, 0.49, 0.46), 3.28, 0.5)  # 12-inch tiles, low contrast
    plain("POTR_SP_Interior_Carpet", (0.10, 0.11, 0.14), 1.0, 0, 0.4, 40)
    brick_like("POTR_SP_Interior_AcousticCeiling", (0.74, 0.74, 0.71), (0.72, 0.72, 0.69), (0.42, 0.42, 0.42), 1.22, 0.61, 0.012, 0.95, 0.0, 0.0)
    emission("POTR_SP_Interior_LightPanel", (1.0, 0.97, 0.90), 1.2)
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
    plain("POTR_SP_Interior_DoorWood", (0.42, 0.25, 0.11), 0.5)  # r03: flush medium-oak doors (interior_layout.md)
    plain("POTR_SP_Interior_Restroom_Partition", (0.45, 0.47, 0.50), 0.4, 0.2)
    plain("POTR_SP_Interior_Porcelain", (0.85, 0.85, 0.83), 0.2)
    plain("POTR_SP_Interior_DonorWall", (0.20, 0.13, 0.07), 0.4)
    plain("POTR_SP_Interior_Plant", (0.04, 0.12, 0.03), 0.8)
    # r03 materials (interior_layout.md: smartlab_potr141 sheet, study2016 lab photos/CAD notes)
    striped_carpet("POTR_SP_Interior_Carpet_TanTile")
    plain("POTR_SP_Interior_SMART_Wall", (0.70, 0.63, 0.49), 0.90)
    plain("POTR_SP_Interior_DoorVision", (0.055, 0.057, 0.054), 0.19, 0.25)
    emission("POTR_SP_Interior_StripLight", (1.0, 0.96, 0.90), 4.0)
    plain("POTR_SP_Interior_CoveBase_Dark", (0.03, 0.025, 0.02), 0.5)
    plain("POTR_SP_Interior_Pegboard", (0.50, 0.50, 0.48), 0.7, 0, 0.6, 120)
    plain("POTR_SP_Interior_Whiteboard", (0.86, 0.86, 0.85), 0.15)
    plain("POTR_SP_Interior_Metal_Blue", (0.12, 0.20, 0.30), 0.45, 0.5)
    plain("POTR_SP_Interior_Cubicle_Fabric", (0.33, 0.33, 0.34), 0.95)
    plain("POTR_SP_Interior_Water", (0.30, 0.50, 0.62), 0.05, 0, 0.35, 6)  # r03: clear water over the printed liner
    pool_liner("POTR_SP_Interior_Pool_Liner")
    plain("POTR_SP_Interior_Pool_Fabric", (0.22, 0.23, 0.225), 0.83, 0.0, 0.25, 15)
    plain("POTR_SP_Interior_Pool_Frame", (0.74, 0.75, 0.76), 0.4)  # grey-white frame tubes, outer liner walls
    plain("POTR_SP_Interior_Net", (0.08, 0.08, 0.08), 0.8)
    plain("POTR_SP_Interior_Cabinet_RedOrange", (0.55, 0.13, 0.04), 0.5)
    plain("POTR_SP_Interior_Metal_DarkFrame", (0.06, 0.055, 0.05), 0.45, 0.6)
    aggregate("POTR_SP_Interior_ExposedAggregate", (0.62, 0.57, 0.50))
    plain("POTR_SP_Tree_Bark", (0.12, 0.09, 0.07), 0.95, 0, 0.4, 20)


def shrub(acc, cx, cy, z0, r, h, mat, seed=0, n=10):
    """Low-poly rounded shrub with SHARED verts (put the bucket in SMOOTH for smooth shading)."""
    prof = [(0.0, 0.55), (0.18, 0.92), (0.45, 1.0), (0.72, 0.86), (0.9, 0.52), (1.0, 0.12)]
    rings = []
    for (fz, fr) in prof:
        ring = []
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (seed % 2)) / n
            j = 1.0 + 0.09 * math.sin(3.0 * a + seed * 1.7) + 0.05 * math.cos(5.0 * a + seed)
            ring.append(len(acc.verts))
            acc.verts.append((cx + r * fr * j * math.cos(a), cy + r * fr * j * math.sin(a), z0 + h * fz))
        rings.append(ring)

    def face(idx):
        acc.faces.append(tuple(idx))
        acc.fmat.append(mat)
        acc.uvs.append([(acc.verts[i][0] + acc.verts[i][2], acc.verts[i][1] + acc.verts[i][2]) for i in idx])

    face(rings[0][::-1])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            k2 = (k + 1) % n
            face([a[k], a[k2], b[k2], b[k]])
    face(rings[-1])


# ----------------------------------------------------------------------------------------------
# Coplanar resolver. Same-facing, coplanar, overlapping faces (also across buckets) make Cycles
# shadow/bounce rays stop on the twin face, which renders as black patches, and they z-fight in
# the viewport. Faces are grouped by plane; higher-priority faces win (trim/metal/glass > coping,
# sills, membrane > walls/precast/brick > plain concrete; then larger area), and every losing
# axis-aligned rectangle is re-cut into rectangles around the winners (UVs mapped affinely).
# ----------------------------------------------------------------------------------------------
SMOOTH = set()
RESOLVE_STATS = {}
RANK_MAT = {
    "POTR_SP_Frame_DarkBronze": 3, "POTR_SP_Rail_Metal": 3, "POTR_SP_Interior_Metal_Grey": 3,
    "POTR_SP_Glass_Window": 3, "POTR_SP_Glass_Storefront": 3, "POTR_SP_Interior_LightPanel": 3,
    "POTR_SP_Interior_DoorWood": 3, "POTR_SP_Interior_ElevatorSteel": 3, "POTR_SP_Interior_Metal_DarkFrame": 3,
    "POTR_SP_Precast_Coping": 2, "POTR_SP_Roof_Membrane": 2,
    "POTR_SP_Concrete": 0, "POTR_SP_Concrete_Foundation": 0,
}


def _rank(bname, mat):
    if bname.endswith("_Precast_Sills"):
        return 2
    return RANK_MAT.get(mat, 1)


def _basis(n):
    if abs(n.z) > 0.999:
        return Vector((1.0, 0.0, 0.0)), Vector((0.0, 1.0, 0.0))
    u = Vector((0.0, 0.0, 1.0)).cross(n)
    u.normalize()
    return u, n.cross(u)


def _two_groups(vals, tol):
    s = sorted(vals)
    if s[1] - s[0] < tol and s[3] - s[2] < tol and s[2] - s[1] > tol:
        return s[0], s[3]
    return None


def _uniq(vals, tol):
    out = []
    for v in sorted(vals):
        if not out or v - out[-1] > tol:
            out.append(v)
    return out


def _inside(q2, x, y):
    c = False
    n = len(q2)
    for i in range(n):
        (x1, y1), (x2, y2) = q2[i], q2[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def _rectilinear_cells(q2, tol):
    """Rectilinear polygon (all edges along U or V) -> merged cell rects; None otherwise."""
    n = len(q2)
    for i in range(n):
        a, b = q2[i], q2[(i + 1) % n]
        if abs(a[0] - b[0]) > tol and abs(a[1] - b[1]) > tol:
            return None
    xs, ys = _uniq([q[0] for q in q2], tol), _uniq([q[1] for q in q2], tol)
    if len(xs) < 2 or len(ys) < 2 or len(xs) * len(ys) > 4000:
        return None
    out = []
    for i in range(len(xs) - 1):
        run = None
        for j in range(len(ys) - 1):
            if _inside(q2, (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2):
                if run is None:
                    run = [xs[i], ys[j], xs[i + 1], ys[j + 1]]
                else:
                    run[3] = ys[j + 1]
            elif run is not None:
                out.append(tuple(run))
                run = None
        if run is not None:
            out.append(tuple(run))
    return out


def _affine(q2, P, T):
    """(u, v) -> (3D point, uv) affine map fitted on the largest vertex triangle of a planar face."""
    best = (0.0, 1, 2)
    for j in range(1, len(q2)):
        for k in range(j + 1, len(q2)):
            a = (q2[j][0] - q2[0][0]) * (q2[k][1] - q2[0][1]) - (q2[k][0] - q2[0][0]) * (q2[j][1] - q2[0][1])
            if abs(a) > abs(best[0]):
                best = (a, j, k)
    det, j, k = best
    if abs(det) < 1e-12:
        return None
    (u0, v0), (u1, v1), (u2, v2) = q2[0], q2[j], q2[k]

    def f(cu, cv):
        du, dv = cu - u0, cv - v0
        s = (du * (v2 - v0) - dv * (u2 - u0)) / det
        t = ((u1 - u0) * dv - (v1 - v0) * du) / det
        return P[0] + (P[j] - P[0]) * s + (P[k] - P[0]) * t, T[0] + (T[j] - T[0]) * s + (T[k] - T[0]) * t
    return f


def _resolve_ngon(acc, fi, P, q2, tol, holes_for, add_rect, st):
    """Rectilinear n-gons (walls with door notches, frame profile caps): occlude, or re-cut around winners."""
    rl = _rectilinear_cells(q2, tol)
    if not rl:
        st["nonrect_skipped"] += 1
        return
    hs = [holes_for(r) for r in rl]
    if not any(hs):
        for r in rl:
            add_rect(r)
        st["ngon_occluders"] += 1
        return
    fmap = _affine(q2, P, [Vector(t) for t in acc.uvs[fi]])
    if fmap is None:
        st["nonrect_skipped"] += 1
        return
    nrm = newell(P)
    mat = acc.fmat[fi]
    acc.faces[fi] = None
    st["ngon_split"] += 1
    for r, h in zip(rl, hs):
        for (a0, b0, a1, b1) in (rects_minus(r, h) if h else [r]):
            cs = [fmap(a0, b0), fmap(a1, b0), fmap(a1, b1), fmap(a0, b1)]
            if newell([c[0] for c in cs]).dot(nrm) < 0:
                cs = cs[::-1]
            base = len(acc.verts)
            acc.verts.extend([tuple(c[0]) for c in cs])
            acc.faces.append(tuple(range(base, base + 4)))
            acc.fmat.append(mat)
            acc.uvs.append([(c[1].x, c[1].y) for c in cs])
            add_rect((a0, b0, a1, b1))
            st["pieces_added"] += 1


def _newell64(pts):
    nx = ny = nz = 0.0
    k = len(pts)
    for i in range(k):
        a, b = pts[i], pts[(i + 1) % k]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    return nx, ny, nz


def resolve_coplanar(tol_off=5e-4, tol=1e-5, cell=2.0):
    # Vertices are float32 (mathutils), so a thin face's own normal can tilt by ~1e-5 and n.p then drifts by
    # ~5e-4 m far from the origin. Plane offsets therefore use the group's area-weighted mean normal (float64).
    groups = {}
    for bname, acc in BUCKETS.items():
        for fi, f in enumerate(acc.faces):
            if f is None:
                continue
            pts = [acc.verts[i] for i in f]
            nx, ny, nz = _newell64(pts)
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            if ln < 1e-12:
                continue
            k = len(pts)
            c = (sum(p[0] for p in pts) / k, sum(p[1] for p in pts) / k, sum(p[2] for p in pts) / k)
            key = (round(nx / ln, 3), round(ny / ln, 3), round(nz / ln, 3))
            groups.setdefault(key, []).append((c, ln * 0.5, bname, fi, (nx, ny, nz)))
    st = dict(clusters_multi=0, faces_checked=0, faces_clipped=0, faces_removed=0, pieces_added=0, nonrect_skipped=0,
              ngon_split=0, ngon_occluders=0)
    for key, raw in groups.items():
        sx, sy, sz = sum(r[4][0] for r in raw), sum(r[4][1] for r in raw), sum(r[4][2] for r in raw)
        sl = math.sqrt(sx * sx + sy * sy + sz * sz)
        nk = (sx / sl, sy / sl, sz / sl)
        items = sorted(((nk[0] * c[0] + nk[1] * c[1] + nk[2] * c[2], area, b, fi) for (c, area, b, fi, _n) in raw),
                       key=lambda t: t[0])
        Uv, Vv = _basis(Vector(nk))
        U, V = tuple(Uv), tuple(Vv)
        clusters, cur = [], [items[0]]
        for it in items[1:]:
            if it[0] - cur[-1][0] <= tol_off:
                cur.append(it)
            else:
                clusters.append(cur)
                cur = [it]
        clusters.append(cur)
        for cl in clusters:
            if len(cl) < 2:
                continue
            st["clusters_multi"] += 1
            recs = sorted(((_rank(b, BUCKETS[b].fmat[fi]), area, b, fi) for (_o, area, b, fi) in cl),
                          key=lambda r: (-r[0], -r[1]))
            grid, accepted = {}, []

            def cells(r):
                for gx in range(int(math.floor(r[0] / cell)), int(math.floor(r[2] / cell)) + 1):
                    for gy in range(int(math.floor(r[1] / cell)), int(math.floor(r[3] / cell)) + 1):
                        yield (gx, gy)

            def add_rect(r):
                k = len(accepted)
                accepted.append(r)
                for c in cells(r):
                    grid.setdefault(c, []).append(k)

            def holes_for(r):
                hits = set()
                for c in cells(r):
                    hits.update(grid.get(c, ()))
                out = []
                for k in hits:
                    a = accepted[k]
                    x0, y0, x1, y1 = max(r[0], a[0]), max(r[1], a[1]), min(r[2], a[2]), min(r[3], a[3])
                    if x1 - x0 > tol and y1 - y0 > tol:
                        out.append((x0, y0, x1, y1))
                return out

            for (_rk, _area, bname, fi) in recs:
                acc = BUCKETS[bname]
                f = acc.faces[fi]
                st["faces_checked"] += 1
                P = [Vector(acc.verts[i]) for i in f]
                q2 = [(p[0] * U[0] + p[1] * U[1] + p[2] * U[2], p[0] * V[0] + p[1] * V[1] + p[2] * V[2]) for p in P]
                labels = None
                if len(f) == 4:
                    gu = _two_groups([q[0] for q in q2], tol)
                    gv = _two_groups([q[1] for q in q2], tol)
                    if gu is not None and gv is not None:
                        (u0, u1), (v0, v1) = gu, gv
                        labels = [(0 if abs(q[0] - u0) < tol else 1, 0 if abs(q[1] - v0) < tol else 1) for q in q2]
                        if len(set(labels)) != 4:
                            labels = None
                if labels is None:
                    _resolve_ngon(acc, fi, P, q2, tol, holes_for, add_rect, st)
                    continue
                r = (u0, v0, u1, v1)
                holes = holes_for(r)
                if not holes:
                    add_rect(r)
                    continue
                pieces = rects_minus(r, holes)
                lab = {lb: i for i, lb in enumerate(labels)}
                P00, P10, P01 = P[lab[(0, 0)]], P[lab[(1, 0)]], P[lab[(0, 1)]]
                T = [Vector(t) for t in acc.uvs[fi]]
                T00, T10, T01 = T[lab[(0, 0)]], T[lab[(1, 0)]], T[lab[(0, 1)]]
                du, dv = u1 - u0, v1 - v0
                mat = acc.fmat[fi]
                acc.faces[fi] = None
                st["faces_clipped" if pieces else "faces_removed"] += 1
                for (a0, b0, a1, b1) in pieces:
                    corner = {(0, 0): (a0, b0), (1, 0): (a1, b0), (1, 1): (a1, b1), (0, 1): (a0, b1)}
                    pts, uvs = [], []
                    for lb in labels:
                        cu, cv = corner[lb]
                        su, sv = (cu - u0) / du, (cv - v0) / dv
                        pts.append(tuple(P00 + (P10 - P00) * su + (P01 - P00) * sv))
                        t = T00 + (T10 - T00) * su + (T01 - T00) * sv
                        uvs.append((t.x, t.y))
                    base = len(acc.verts)
                    acc.verts.extend(pts)
                    acc.faces.append(tuple(range(base, base + 4)))
                    acc.fmat.append(mat)
                    acc.uvs.append(uvs)
                    add_rect((a0, b0, a1, b1))
                    st["pieces_added"] += 1
    RESOLVE_STATS.update(st)
    return st


def _compact(acc):
    verts, faces, fmat, uvs, remap = [], [], [], [], {}
    for f, m, uv in zip(acc.faces, acc.fmat, acc.uvs):
        if f is None:
            continue
        nf = []
        for vi in f:
            j = remap.get(vi)
            if j is None:
                j = remap[vi] = len(verts)
                verts.append(acc.verts[vi])
            nf.append(j)
        faces.append(tuple(nf))
        fmat.append(m)
        uvs.append(uv)
    return verts, faces, fmat, uvs


GRADE_STATS = {}


def clip_below_grade(zg=0.0, eps=1e-4):
    """Brief 1.5 below-grade ruling (r02): nothing may sit below grade, because sp_render puts SP_Ground at the asset's
    lowest z. Safety net after the builders (which no longer emit below-grade parts): faces that lie entirely below zg
    are dropped, faces that cross zg are clipped to z >= zg (UVs interpolated). Counts go to the build report."""
    st = {"grade_z": zg, "faces_dropped": {}, "faces_clipped": {}}
    for name, acc in BUCKETS.items():
        nd = nc = 0
        for fi, f in enumerate(acc.faces):
            if f is None:
                continue
            pts = [acc.verts[v] for v in f]
            zs = [p[2] for p in pts]
            if min(zs) >= zg - eps:
                continue
            if max(zs) <= zg + eps:
                acc.faces[fi] = None
                nd += 1
                continue
            uvs = acc.uvs[fi]
            op, ou = [], []
            n = len(pts)
            for i in range(n):
                p, q, a, b = pts[i], pts[(i + 1) % n], uvs[i], uvs[(i + 1) % n]
                pin, qin = p[2] >= zg - eps, q[2] >= zg - eps
                if pin:
                    op.append((p[0], p[1], max(p[2], zg)))
                    ou.append(tuple(a))
                if pin != qin:
                    t = (zg - p[2]) / (q[2] - p[2])
                    op.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]), zg))
                    ou.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
            keep_p, keep_u = [], []
            for p, u in zip(op, ou):
                if not keep_p or (Vector(p) - Vector(keep_p[-1])).length > 1e-7:
                    keep_p.append(p)
                    keep_u.append(u)
            if len(keep_p) > 1 and (Vector(keep_p[0]) - Vector(keep_p[-1])).length <= 1e-7:
                keep_p.pop()
                keep_u.pop()
            if len(keep_p) < 3 or newell([Vector(p) for p in keep_p]).length < 1e-10:
                acc.faces[fi] = None
                nd += 1
                continue
            base = len(acc.verts)
            acc.verts.extend(keep_p)
            acc.faces[fi] = tuple(range(base, base + len(keep_p)))
            acc.uvs[fi] = keep_u
            nc += 1
        if nd:
            st["faces_dropped"][name] = nd
        if nc:
            st["faces_clipped"][name] = nc
    GRADE_STATS.update(st)
    return st


def finalize(coll, root):
    clip_below_grade()
    resolve_coplanar()
    made = []
    for name, acc in BUCKETS.items():
        verts, faces, fmats, fuvs = _compact(acc)
        if not faces:
            continue
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], faces)
        names = []
        for mname in fmats:
            if mname not in names:
                names.append(mname)
        for mname in names:
            me.materials.append(MATS[mname])
        idx = {n: i for i, n in enumerate(names)}
        me.polygons.foreach_set("material_index", [idx[m] for m in fmats])
        uvl = me.uv_layers.new(name="UVMap")
        flat = []
        for f in fuvs:
            for u, v in f:
                flat.extend((u, v))
        uvl.data.foreach_set("uv", flat)
        if name in SMOOTH:
            try:
                me.shade_smooth()
            except Exception:
                me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.validate(clean_customdata=False)
        me.update()
        ob = bpy.data.objects.new(name, me)
        coll.objects.link(ob)
        ob.parent = root
        ob.matrix_parent_inverse = Matrix.Identity(4)
        ob["rossen_sp_evidence"] = acc.evidence
        made.append(ob)
    return made
