"""Lambertus Hall (lambertus_hall): second-pass builder, Rossen next30 batch (2026-12-07).

Rebuilds modular/buildings/lambertus_hall.blend from a factory-empty file in the
asset's local frame: metres, +X east, +Y north, origin at the manifest placement
origin. The footprint is the official Purdue GIS polygon (FID 433, BLDG_ABBR LMBS,
audit/lambertus_hall/sources/purdue_fid433.json), converted with the first-pass
builder's local geographic approximation. The main walls follow the ring exactly;
only three collinear split vertices and a 2 cm south-wall jog are merged.

Evidence (see the dossier for measured versus estimated values):
  research/second_pass/buildings/lambertus_hall/README.md      exterior schedules
  research/second_pass/buildings/lambertus_hall/interior_layout.md  interior layout
  audit/lambertus_hall/second_pass/reference_index.json         sources
Heights: the west bay transoms, the coping, the L5 band and ribbon, the sign, the east service
entrance and the roof plant footprints follow the research lead's measured answers (commit
2042dca8); the other heights are estimates (+-0.5 m). The north and east faces are plan- and
photo-derived. Interior: five floor plates with slabs at the facade floor lines; the west high bay
(L1-L2) with machine tools, benching and the east strip rooms; double-height east notch alcoves (L1-L2)
open to the corridor, glazed on the ring line, with a teal end wall, a banquette set and a round
table (bsa_n292, plan B, research 3777ce19); two L4 west teaching labs with butcher-block
benches, instrument shelves and cord drops (ennead_dsc6339); L1-L5 rooms, corridors, service cores
and shafts and the NE stair traced from the BSA project-story
plans B-F (labelled estimates where the plans are unreadable); furniture keeps clear of door
swings, cores and other furniture. Every room is listed in audit/lambertus_hall/second_pass/<rev>/
interior_rooms.json (level, kind, wall faces); interior_layout.md gives the basis.

Run from the working-copy root through the batch wrapper:
  python audit/second_pass_rossen_next30/tools/run_blender.py --building lambertus_hall -- \
      --python modular/buildings/build_lambertus_hall_second_pass.py [-- --out C:\\abs\\file.blend]
Without --out the asset is saved to its official path. The build is deterministic.
"""
import bpy
import bmesh
import json
import math
import os
import sys
from mathutils import Vector, Matrix

REVISION = "r07"
BUILDING_ID = "lambertus_hall"
COLLECTION = "Asset_lambertus_hall"
SCENE = "Building_lambertus_hall"
SHELL_NAME = "Lambertus Hall | GIS perimeter shell"
BASE_SHA = "eb394e18632ce5e4b7fc4d41894e88c52a58a36ee1bc1b0cf9f334df3c4d49ad"


def find_root():
    d = os.path.dirname(os.path.abspath(__file__))
    while True:
        if os.path.isdir(os.path.join(d, "audit", "second_pass_rossen_next30")):
            return d
        nd = os.path.dirname(d)
        if nd == d:
            raise RuntimeError("working-copy root not found above " + __file__)
        d = nd


ROOT = find_root()
ASSET = os.path.join(ROOT, "modular", "buildings", "lambertus_hall.blend")
SOURCE = os.path.join(ROOT, "audit", "lambertus_hall", "sources", "purdue_fid433.json")
ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = ASSET
if "--out" in ARGV:
    OUT = os.path.abspath(ARGV[ARGV.index("--out") + 1])

LON0, LAT0 = (-86.9117600, 40.4276100)
X_SCALE = 111412.84 * math.cos(math.radians(40.4274))
Y_SCALE = 111040.0

# ---------------------------------------------------------------- levels (estimates)
T = 0.50            # main wall thickness (outer brick face to inner finish)
SLAB = 0.35         # slab thickness; slab top = level
LV = [0.0, 4.4, 8.4, 12.4, 16.2]   # L1..L5 floor levels
ROOF = 20.3         # roof deck top
PARAPET = 21.12     # parapet brick top; the 0.32 m metal coping caps it at 21.44 (research 2042dca8)
TOPS = LV[1:] + [ROOF]
G_CW = 0.42         # curtain-wall glass depth behind the brick face
G_PW = 0.22         # punched-window glass depth (east)
T_NB = 0.14         # east notch backs: the curtain wall sits ON the FID 433 notch line (research 3777ce19)
G_NB = 0.05         # east notch-back glass depth behind the ring line
XV = 17.00          # east face of the L2 corridor wall over the east notch alcoves (plan C, research 3777ce19)


def ceil_of(i):
    """underside of the slab above level index i (0 = L1)"""
    return TOPS[i] - SLAB


def xy(lon, lat):
    return ((lon - LON0) * X_SCALE, (lat - LAT0) * Y_SCALE)


# ---------------------------------------------------------------- geometry accumulation
def newell(pts):
    n = Vector((0.0, 0.0, 0.0))
    m = len(pts)
    for i in range(m):
        a = pts[i]
        b = pts[(i + 1) % m]
        n.x += (a.y - b.y) * (a.z + b.z)
        n.y += (a.z - b.z) * (a.x + b.x)
        n.z += (a.x - b.x) * (a.y + b.y)
    return n


class Part:
    """Geometry for one object (one mesh, several material slots)."""

    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []
        self.fmat = []
        self.fsmooth = []
        self.mats = []
        self.props = {}

    def face(self, pts, mat, normal=None, smooth=False):
        pts = [Vector(p) for p in pts]
        if len(pts) < 3:
            return
        if normal is not None:
            if newell(pts).dot(Vector(normal)) < 0:
                pts.reverse()
        if mat not in self.mats:
            self.mats.append(mat)
        b = len(self.verts)
        self.verts.extend((p.x, p.y, p.z) for p in pts)
        self.faces.append(tuple(range(b, b + len(pts))))
        self.fmat.append(self.mats.index(mat))
        self.fsmooth.append(smooth)


PARTS = {}
PART_ORDER = []


def part(name):
    p = PARTS.get(name)
    if p is None:
        p = PARTS[name] = Part(name)
        PART_ORDER.append(name)
    return p


# face order: -Z, +Z, -Y, +Y, -X, +X (windings verified right-handed)
BOX_FACES = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5))
BOX_KEYS = ("-z", "+z", "-y", "+y", "-x", "+x")


def box(p, mat, x0, y0, z0, x1, y1, z1, skip=()):
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    z0, z1 = min(z0, z1), max(z0, z1)
    if x1 - x0 < 1e-5 or y1 - y0 < 1e-5 or z1 - z0 < 1e-5:
        return
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    for k, f in enumerate(BOX_FACES):
        if BOX_KEYS[k] in skip:
            continue
        p.face([v[i] for i in f], mat)


def obox(p, mat, o, U, V, W, su, sv, sw, skip=()):
    """Box spanning o + U*[0,su] + V*[0,sv] + W*[0,sw] (U,V,W orthonormal)."""
    o = Vector(o)
    U = Vector(U) * su
    V = Vector(V) * sv
    W = Vector(W) * sw
    if U.length < 1e-6 or V.length < 1e-6 or W.length < 1e-6:
        return
    v = [o, o + U, o + U + V, o + V, o + W, o + U + W, o + U + V + W, o + V + W]
    hand = U.cross(V).dot(W) >= 0
    for k, f in enumerate(BOX_FACES):
        if BOX_KEYS[k] in skip:
            continue
        idx = f if hand else tuple(reversed(f))
        p.face([v[i] for i in idx], mat)


def cyl(p, mat, a, b, r, seg=12, caps=True, smooth=True):
    a = Vector(a)
    b = Vector(b)
    ax = b - a
    if ax.length < 1e-6:
        return
    ax.normalize()
    t = Vector((1, 0, 0)) if abs(ax.x) < 0.9 else Vector((0, 1, 0))
    u = ax.cross(t).normalized()
    v = ax.cross(u)
    ring = [(u * math.cos(2 * math.pi * i / seg) + v * math.sin(2 * math.pi * i / seg)) * r for i in range(seg)]
    for i in range(seg):
        j = (i + 1) % seg
        mid = (ring[i] + ring[j]) * 0.5
        p.face([a + ring[i], a + ring[j], b + ring[j], b + ring[i]], mat, normal=mid, smooth=smooth)
    if caps:
        p.face([a + q for q in ring], mat, normal=-ax)
        p.face([b + q for q in ring], mat, normal=ax)


def bar(p, mat, a, b, w, h=None):
    """Square-section bar between two points (axis-aligned section around a line)."""
    a = Vector(a)
    b = Vector(b)
    h = w if h is None else h
    ax = b - a
    L = ax.length
    if L < 1e-6:
        return
    U = ax / L
    up = Vector((0, 0, 1)) if abs(U.z) < 0.95 else Vector((1, 0, 0))
    V = up.cross(U).normalized()
    W = U.cross(V).normalized()
    o = a - V * (w / 2) - W * (h / 2)
    obox(p, mat, o, U, V, W, L, w, h)


def area2(poly):
    s = 0.0
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        s += x0 * y1 - x1 * y0
    return 0.5 * s


def clean(poly, tol=1e-4):
    out = []
    for q in poly:
        if not out or abs(q[0] - out[-1][0]) > tol or abs(q[1] - out[-1][1]) > tol:
            out.append((q[0], q[1]))
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) <= tol and abs(out[0][1] - out[-1][1]) <= tol:
        out.pop()
    changed = True
    while changed and len(out) > 3:
        changed = False
        for i in range(len(out)):
            a = out[i - 1]
            b = out[i]
            c = out[(i + 1) % len(out)]
            cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if abs(cr) < 1e-6:
                out.pop(i)
                changed = True
                break
    return out


def clip_half(poly, a, b, c):
    """Keep the part with a*x + b*y + c >= 0 (Sutherland-Hodgman)."""
    out = []
    n = len(poly)
    for i in range(n):
        P = poly[i]
        Q = poly[(i + 1) % n]
        fp = a * P[0] + b * P[1] + c
        fq = a * Q[0] + b * Q[1] + c
        if fp >= 0:
            out.append(P)
        if (fp >= 0) != (fq >= 0):
            t = fp / (fp - fq)
            out.append((P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t))
    return out


def clip_box(poly, x0=None, x1=None, y0=None, y1=None):
    if x0 is not None:
        poly = clip_half(poly, 1, 0, -x0)
    if x1 is not None and poly:
        poly = clip_half(poly, -1, 0, x1)
    if y0 is not None and poly:
        poly = clip_half(poly, 0, 1, -y0)
    if y1 is not None and poly:
        poly = clip_half(poly, 0, -1, y1)
    if len(poly) < 3:
        return []
    poly = clean(poly)
    if len(poly) < 3 or abs(area2(poly)) < 0.01:
        return []
    return poly


def offset_poly(poly, d):
    """Miter offset of a simple polygon by d towards its inside; keeps vertex order."""
    ccw = area2(poly) > 0
    P = poly if ccw else poly[::-1]
    n = len(P)
    lines = []
    for i in range(n):
        a = Vector((P[i][0], P[i][1], 0))
        b = Vector((P[(i + 1) % n][0], P[(i + 1) % n][1], 0))
        dv = (b - a).normalized()
        nl = Vector((-dv.y, dv.x, 0))
        lines.append((a + nl * d, dv))
    out = []
    for i in range(n):
        p1, d1 = lines[i - 1]
        p2, d2 = lines[i]
        den = d1.x * d2.y - d1.y * d2.x
        if abs(den) < 1e-9:
            q = p2
        else:
            t = ((p2.x - p1.x) * d2.y - (p2.y - p1.y) * d2.x) / den
            q = p1 + d1 * t
        out.append((q.x, q.y))
    return out if ccw else out[::-1]


def prism(p, mat, poly, z0, z1, mat_bottom=None, mat_side=None, top=True, bottom=True, sides=True):
    poly = clean(poly)
    if len(poly) < 3:
        return
    if area2(poly) < 0:
        poly = poly[::-1]
    n = len(poly)
    if top:
        p.face([(x, y, z1) for x, y in poly], mat, normal=(0, 0, 1))
    if bottom:
        p.face([(x, y, z0) for x, y in poly], mat_bottom or mat, normal=(0, 0, -1))
    if sides:
        for i in range(n):
            ax_, ay = poly[i]
            bx, by = poly[(i + 1) % n]
            p.face([(ax_, ay, z0), (bx, by, z0), (bx, by, z1), (ax_, ay, z1)], mat_side or mat,
                   normal=(by - ay, -(bx - ax_), 0))


def extrude_profile(p, mat, prof, origin, A, B, E):
    """prof: simple polygon in (a, b); 3D = origin + A*a + B*b, extruded by vector E."""
    o = Vector(origin)
    A = Vector(A)
    B = Vector(B)
    E = Vector(E)
    if area2(prof) < 0:
        prof = prof[::-1]
    P0 = [o + A * a + B * b for a, b in prof]
    P1 = [q + E for q in P0]
    p.face(P0, mat, normal=-E)
    p.face(P1, mat, normal=E)
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        (a0, b0), (a1, b1) = prof[i], prof[j]
        nn = A * (b1 - b0) + B * (-(a1 - a0))
        p.face([P0[i], P0[j], P1[j], P1[i]], mat, normal=nn)


# ---------------------------------------------------------------- materials
MATS = {}


def _new_mat(name, viewport):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (viewport[0], viewport[1], viewport[2], 1.0)
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (900, 0)
    MATS[name] = m
    return m, nt, out


def set_in(node, name, val):
    s = node.inputs.get(name)
    if s is not None:
        try:
            s.default_value = val
        except Exception:
            pass


def sock(node, ident, outputs=False):
    coll = node.outputs if outputs else node.inputs
    for s in coll:
        if s.identifier == ident:
            return s
    raise KeyError(ident)


def mnode(nt, op, a, b=None, c=None):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def principled(nt, color, rough=0.5, metal=0.0, spec=0.5):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    set_in(b, "Base Color", (color[0], color[1], color[2], 1.0))
    set_in(b, "Roughness", rough)
    set_in(b, "Metallic", metal)
    set_in(b, "Specular IOR Level", spec)
    return b


def mat_basic(name, color, rough=0.6, metal=0.0, spec=0.5, noise=0.0, noise_scale=4.0):
    m, nt, out = _new_mat(name, color)
    b = principled(nt, color, rough, metal, spec)
    if noise > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        set_in(nz, "Scale", noise_scale)
        set_in(nz, "Detail", 3.0)
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        sock(mix, "Factor_Float").default_value = noise
        sock(mix, "A_Color").default_value = (color[0], color[1], color[2], 1.0)
        nt.links.new(nz.outputs["Color"], sock(mix, "B_Color"))
        brt = nt.nodes.new("ShaderNodeBrightContrast")
        nt.links.new(sock(mix, "Result_Color", True), brt.inputs["Color"])
        set_in(brt, "Bright", noise * 0.45)
        nt.links.new(brt.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return name


def mat_brick(name):
    m, nt, out = _new_mat(name, (0.36, 0.13, 0.08))
    N, L = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord")
    sp = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sp.inputs[0])
    sn = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Normal"], sn.inputs[0])
    ax = mnode(nt, "ABSOLUTE", sn.outputs[0])
    ay = mnode(nt, "ABSOLUTE", sn.outputs[1])
    u = mnode(nt, "ADD", mnode(nt, "MULTIPLY", ax, sp.outputs[1]), mnode(nt, "MULTIPLY", ay, sp.outputs[0]))
    cb = N.new("ShaderNodeCombineXYZ")
    L.new(u, cb.inputs[0])
    L.new(sp.outputs[2], cb.inputs[1])
    br = N.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.offset_frequency = 2
    br.squash = 1.0
    br.squash_frequency = 2
    set_in(br, "Scale", 1.0)
    set_in(br, "Mortar Size", 0.0095)
    set_in(br, "Mortar Smooth", 0.1)
    set_in(br, "Bias", 0.0)
    set_in(br, "Brick Width", 0.2032)
    set_in(br, "Row Height", 0.0677)
    set_in(br, "Color1", (0.0, 0.0, 0.0, 1.0))
    set_in(br, "Color2", (1.0, 1.0, 1.0, 1.0))
    set_in(br, "Mortar", (0.5, 0.5, 0.5, 1.0))
    L.new(cb.outputs[0], br.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "CONSTANT"
    # r03: warmer, brighter terracotta; the dark header stop is rarer and lighter (review r02)
    stops = [(0.0, (0.145, 0.050, 0.028)), (0.14, (0.365, 0.113, 0.050)), (0.28, (0.450, 0.155, 0.085)),
             (0.55, (0.550, 0.183, 0.077)), (0.78, (0.430, 0.125, 0.048)), (0.93, (0.300, 0.100, 0.060))]
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = (*stops[0][1], 1.0)
    cr.elements[1].position = stops[1][0]
    cr.elements[1].color = (*stops[1][1], 1.0)
    for pos, col in stops[2:]:
        e = cr.elements.new(pos)
        e.color = (*col, 1.0)
    L.new(br.outputs["Color"], ramp.inputs["Fac"])
    mix = N.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MIX"
    L.new(br.outputs["Fac"], sock(mix, "Factor_Float"))
    L.new(ramp.outputs["Color"], sock(mix, "A_Color"))
    sock(mix, "B_Color").default_value = (0.39, 0.345, 0.29, 1.0)
    b = principled(nt, (0.36, 0.13, 0.08), rough=0.86, spec=0.3)
    L.new(sock(mix, "Result_Color", True), b.inputs["Base Color"])
    bump = N.new("ShaderNodeBump")
    bump.invert = True
    set_in(bump, "Strength", 0.35)
    set_in(bump, "Distance", 0.01)
    L.new(br.outputs["Fac"], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], b.inputs["Normal"])
    L.new(b.outputs[0], out.inputs["Surface"])
    return name


def mat_glass(name, tint, refl, fmin, fscale, rough=0.03):
    m, nt, out = _new_mat(name, (tint[0] * 0.5, tint[1] * 0.5, tint[2] * 0.5))
    N, L = nt.nodes, nt.links
    tr = N.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (tint[0], tint[1], tint[2], 1.0)
    gl = principled(nt, refl, rough=rough, metal=1.0)
    fr = N.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.52
    fac = mnode(nt, "MULTIPLY_ADD", fr.outputs["Fac"], fscale, fmin)
    mix = N.new("ShaderNodeMixShader")
    L.new(fac, mix.inputs[0])
    L.new(tr.outputs[0], mix.inputs[1])
    L.new(gl.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs["Surface"])
    return name


def mat_grating(name, color):
    """open bar grating: brick-texture mortar lines are the bars, the cells are transparent"""
    m, nt, out = _new_mat(name, color)
    N, L = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord")
    br = N.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.squash = 1.0
    set_in(br, "Scale", 1.0)
    set_in(br, "Mortar Size", 0.006)
    set_in(br, "Mortar Smooth", 0.0)
    set_in(br, "Brick Width", 0.03)
    set_in(br, "Row Height", 0.10)
    L.new(tc.outputs["Object"], br.inputs["Vector"])
    tr = N.new("ShaderNodeBsdfTransparent")
    b = principled(nt, color, rough=0.5, metal=0.2)
    mix = N.new("ShaderNodeMixShader")
    L.new(br.outputs["Fac"], mix.inputs[0])
    L.new(tr.outputs[0], mix.inputs[1])
    L.new(b.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs["Surface"])
    return name


def mat_tile_ceiling(name):
    """0.6 m acoustic lay-in tiles with a thin white T-bar grid (procedural)"""
    m, nt, out = _new_mat(name, (0.80, 0.80, 0.78))
    N, L = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord")
    br = N.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.squash = 1.0
    set_in(br, "Scale", 1.0)
    set_in(br, "Mortar Size", 0.012)
    set_in(br, "Mortar Smooth", 0.0)
    set_in(br, "Brick Width", 0.6)
    set_in(br, "Row Height", 0.6)
    set_in(br, "Color1", (0.74, 0.74, 0.72, 1.0))
    set_in(br, "Color2", (0.76, 0.76, 0.74, 1.0))
    set_in(br, "Mortar", (0.90, 0.90, 0.89, 1.0))
    L.new(tc.outputs["Object"], br.inputs["Vector"])
    b = principled(nt, (0.76, 0.76, 0.74), rough=0.9)
    L.new(br.outputs["Color"], b.inputs["Base Color"])
    L.new(b.outputs[0], out.inputs["Surface"])
    return name


def mat_emit(name, color, strength):
    m, nt, out = _new_mat(name, color)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (color[0], color[1], color[2], 1.0)
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], out.inputs["Surface"])
    return name


def make_materials():
    M = {}
    M["brick"] = mat_brick("LMBS brick (Glen-Gery 160-M blend, procedural)")
    M["coping"] = mat_basic("LMBS coping, dark metal", (0.030, 0.030, 0.032), 0.45, 0.5)
    M["glass"] = mat_glass("LMBS exterior glass", (0.14, 0.17, 0.19), (0.31, 0.34, 0.37), 0.60, 0.40)
    M["glass_int"] = mat_glass("LMBS interior glass", (0.86, 0.89, 0.89), (0.60, 0.62, 0.62), 0.10, 0.60)
    M["spandrel"] = mat_basic("LMBS spandrel panel, reflective blue-grey glass", (0.090, 0.105, 0.120), 0.08, 0.35,
                              0.8)
    M["shelf"] = mat_basic("LMBS steel shelf angle, painted brick-dark", (0.16, 0.07, 0.05), 0.7, 0.2)
    M["frame_int"] = mat_basic("LMBS int partition mullions, clear anodised", (0.62, 0.62, 0.61), 0.35, 0.8)
    M["frame"] = mat_basic("LMBS frames and fins, dark bronze", (0.035, 0.032, 0.030), 0.40, 0.6)
    M["sill"] = mat_basic("LMBS metal sill, aluminium", (0.42, 0.42, 0.41), 0.35, 0.8)
    M["letters"] = mat_basic("LMBS letters, patinated bronze", (0.105, 0.072, 0.043), 0.43, 0.67)
    M["membrane"] = mat_basic("LMBS roof membrane, dark grey", (0.042, 0.044, 0.047), 0.90, 0.0, 0.3, 0.25, 2.0)
    M["cricket"] = mat_basic("LMBS roof cricket strip, membrane seam", (0.16, 0.16, 0.16), 0.85)
    M["silver"] = mat_basic("LMBS satin silver entrance rainscreen", (.53, .58, .61), .41, .34)
    M["vision"] = mat_glass("LMBS north neutral reflective glass", (.095,.115,.135), (.23,.26,.29), .54, .46)
    M["curb"] = mat_basic("LMBS rooftop equipment enclosure, white", (0.78, 0.78, 0.76), 0.6, 0.1)
    M["screen"] = mat_basic("LMBS mechanical screen louvres", (0.50, 0.51, 0.51), 0.50, 0.3)
    M["ahu"] = mat_basic("LMBS rooftop unit casing", (0.60, 0.61, 0.60), 0.45, 0.2)
    M["duct"] = mat_basic("LMBS exhaust duct, galvanised", (0.52, 0.53, 0.54), 0.35, 0.9)
    M["canopy"] = mat_basic("LMBS canopy and door frames, dark metal", (0.040, 0.040, 0.045), 0.45, 0.5)
    M["ohdoor"] = mat_basic("LMBS overhead door panels", (0.46, 0.48, 0.49), 0.45, 0.4)
    M["bollard"] = mat_basic("LMBS bollard, dark grey", (0.07, 0.07, 0.075), 0.5, 0.3)
    M["concrete"] = mat_basic("LMBS concrete curb and base", (0.42, 0.41, 0.39), 0.85, 0.0, 0.3, 0.12, 3.0)
    M["ceiling"] = mat_basic("LMBS int exposed ceiling, light grey", (0.62, 0.62, 0.61), 0.9)
    M["wall"] = mat_basic("LMBS int painted wall, white", (0.78, 0.78, 0.76), 0.9)
    M["floor"] = mat_basic("LMBS int polished concrete floor", (0.34, 0.33, 0.31), 0.35, 0.0, 0.5, 0.2, 1.5)
    M["carpet"] = mat_basic("LMBS int carpet tile, blue-grey", (0.075, 0.085, 0.10), 1.0, 0.0, 0.2, 0.3, 6.0)
    M["carpet_alc"] = mat_basic("LMBS int alcove inset carpet, blue", (0.025, 0.085, 0.25), 1.0, 0.0, 0.2, 0.3, 6.0)
    M["wood"] = mat_basic("LMBS int light wood (slats, panels)", (0.46, 0.31, 0.17), 0.6, 0.0, 0.5, 0.25, 9.0)
    M["yellow"] = mat_basic("LMBS int crane and safety yellow", (0.85, 0.55, 0.03), 0.45, 0.1)
    M["lab_floor"] = mat_basic("LMBS teaching lab graphite flooring", (0.068, 0.071, 0.076), 0.45)
    M["tile_ceil"] = mat_tile_ceiling("LMBS int acoustic lay-in ceiling, white grid")
    M["duct_int"] = mat_basic("LMBS int spiral duct, galvanised", (0.60, 0.61, 0.62), 0.3, 0.9)
    M["rail_white"] = mat_basic("LMBS int white guard rail", (0.80, 0.80, 0.78), 0.5)
    M["steel"] = mat_basic("LMBS int structural steel, grey", (0.30, 0.31, 0.32), 0.5, 0.4)
    M["dark"] = mat_basic("LMBS int dark metal (legs, frames)", (0.035, 0.035, 0.038), 0.5, 0.4)
    M["table"] = mat_basic("LMBS int table top, white laminate", (0.74, 0.73, 0.70), 0.4)
    M["chair_blue"] = mat_basic("LMBS int chair, blue", (0.06, 0.12, 0.30), 0.6)
    M["chair_green"] = mat_basic("LMBS int chair, green", (0.10, 0.25, 0.14), 0.6)
    M["fabric"] = mat_basic("LMBS int task chair, dark fabric", (0.06, 0.06, 0.065), 0.9)
    M["orange"] = mat_basic("LMBS int lounge fabric, orange", (0.72, 0.25, 0.04), 0.85)
    M["blue_fab"] = mat_basic("LMBS int lounge fabric, blue", (0.05, 0.11, 0.28), 0.85)
    M["epoxy"] = mat_basic("LMBS int lab bench top, black epoxy", (0.025, 0.025, 0.027), 0.3)
    M["butcher"] = mat_basic("LMBS int teaching bench top, butcher-block maple", (0.58, 0.38, 0.18), 0.55, 0.0,
                             0.5, 0.25, 9.0)
    M["maple"] = mat_basic("LMBS int pale maple (north lobby slat wall, soffit, box fascia, benches)",
                           (0.60, 0.42, 0.24), 0.55, 0.0, 0.5, 0.25, 9.0)
    M["teal"] = mat_basic("LMBS int alcove accent wall, teal blue", (0.06, 0.16, 0.22), 0.85)
    M["cabinet"] = mat_basic("LMBS int lab casework, light grey", (0.62, 0.63, 0.63), 0.5)
    M["machine"] = mat_basic("LMBS int machine casing, grey-white", (0.55, 0.57, 0.58), 0.45, 0.2)
    M["core"] = mat_basic("LMBS int service core, grey", (0.40, 0.40, 0.41), 0.8)
    M["accent"] = mat_basic("LMBS int classroom accent wall, blue", (0.07, 0.15, 0.34), 0.8)
    M["stair"] = mat_basic("LMBS int stair concrete", (0.44, 0.43, 0.41), 0.7)
    M["screen_av"] = mat_basic("LMBS int display screen, black", (0.01, 0.01, 0.012), 0.2)
    M["led"] = mat_emit("LMBS int linear LED fixture", (1.0, 0.93, 0.84), 1.8)
    M["cord_white"] = mat_basic("LMBS int cord-drop reel, white", (0.80, 0.80, 0.78), 0.5)
    M["led_hb"] = mat_emit("LMBS int round high-bay LED lens", (1.0, 0.95, 0.88), 14.0)
    return M


MAT = {}


# ---------------------------------------------------------------- footprint (GIS ring FID 433)
def load_ring():
    with open(SOURCE, "r", encoding="utf-8") as f:
        feat = json.load(f)["features"][0]
    at = feat.get("attributes", {})
    assert int(at.get("FID", -1)) == 433 and at.get("BLDG_ABBR") == "LMBS", at
    ring = [xy(q[0], q[1]) for q in feat["geometry"]["rings"][0]]
    if abs(ring[0][0] - ring[-1][0]) < 1e-9 and abs(ring[0][1] - ring[-1][1]) < 1e-9:
        ring.pop()
    assert len(ring) == 39 and abs(ring[0][0] + 2.330) < 0.02 and abs(ring[0][1] - 35.655) < 0.02, ring[:2]
    assert area2(ring) < 0, "ring expected clockwise"
    return ring


V = load_ring()
# main block: ring vertices 12..38 closed by the line v38 -> v12 above the vestibule; merged: the
# collinear split vertices 14, 23, 36 and the south party-wall jog vertices 25, 26 (<= 2 cm off line)
MAIN_IDX = [12, 13, 15, 16, 17, 18, 19, 20, 21, 22, 24, 27, 28, 29, 30, 31, 32, 33, 34, 35, 37, 38]
MAIN = [V[i] for i in MAIN_IDX]
# NW two-storey projection (vestibule + meeting room): open chain v38 -> v12 along the ring
# (the 3 cm edge 4 and the 1.7 cm edge 10 are merged)
PJ_IDX = [38, 0, 1, 2, 3, 4, 6, 7, 8, 9, 10, 12]
PJ = [V[i] for i in PJ_IDX]
T_PJ = 0.30
PJ_ROOF = 8.30
PJ_TOP = 8.90


class Edge:
    def __init__(self, a, b, name, T):
        self.a = Vector((a[0], a[1], 0.0))
        self.b = Vector((b[0], b[1], 0.0))
        d = self.b - self.a
        self.L = d.length
        self.D = d / self.L
        self.N = Vector((-self.D.y, self.D.x, 0.0))   # outward normal (ring is clockwise)
        self.name = name
        self.T = T
        self.yaxis = abs(self.D.y) >= abs(self.D.x)

    def u(self, w):
        """world coordinate along the dominant axis (y for N-S walls, x for E-W walls) -> u"""
        if self.yaxis:
            return (w - self.a.y) / self.D.y
        return (w - self.a.x) / self.D.x

    def P(self, u, d, z):
        """point at distance u along the edge, depth d inward from the outer face, height z"""
        q = self.a + self.D * u - self.N * d
        return Vector((q.x, q.y, z))


def chain_edges(pts, names, T, closed):
    """T: one wall depth, or one per edge"""
    n = len(pts)
    m = n if closed else n - 1
    Ts = list(T) if isinstance(T, (list, tuple)) else [T] * m
    E = [Edge(pts[i], pts[(i + 1) % n], names[i], Ts[i]) for i in range(m)]
    # reflex (left-turn) corners of a clockwise outline: extend the incoming wall by the depth of the
    # outgoing wall
    for i in range(m):
        E[i].ext0 = 0.0
        E[i].ext1 = 0.0
    for i in range(m if closed else m - 1):
        j = (i + 1) % m
        if E[i].D.cross(E[j].D).z > 0.3:
            E[i].ext1 = E[j].T
    return E


def wall(p, e, z0, z1, ops, m_out=None, m_in=None, m_rev=None, z_roof=None, ends=(), bottom=False, top=True):
    """Wall ribbon along edge e, depth 0 (outer face) .. e.T; ops = [(w0, w1, zb, zt)] openings
    in world coordinates along the edge's dominant axis. Inner face above z_roof uses m_out."""
    m_out = m_out or MAT["brick"]
    m_in = m_in or MAT["wall"]
    m_rev = m_rev or MAT["brick"]
    u0, u1 = -e.ext0, e.L + e.ext1
    rects = []
    for w0, w1, zb, zt in ops:
        a, b = sorted((e.u(w0), e.u(w1)))
        a, b = max(a, u0), min(b, u1)
        zb, zt = max(zb, z0), min(zt, z1)
        if b - a > 1e-3 and zt - zb > 1e-3:
            rects.append((a, b, zb, zt))
    us = sorted(set([u0, u1] + [r[0] for r in rects] + [r[1] for r in rects]))
    zl = [z0, z1] + [r[2] for r in rects] + [r[3] for r in rects]
    if z_roof is not None and z0 < z_roof < z1:
        zl.append(z_roof)
    zs = sorted(set(zl))
    T = e.T
    for i in range(len(us) - 1):
        for j in range(len(zs) - 1):
            ua, ub, za, zb_ = us[i], us[i + 1], zs[j], zs[j + 1]
            uc, zc = (ua + ub) / 2, (za + zb_) / 2
            if any(r[0] < uc < r[1] and r[2] < zc < r[3] for r in rects):
                continue
            p.face([e.P(ua, 0, za), e.P(ub, 0, za), e.P(ub, 0, zb_), e.P(ua, 0, zb_)], m_out, normal=e.N)
            mi = m_out if (z_roof is not None and za >= z_roof - 1e-6) else m_in
            p.face([e.P(ua, T, za), e.P(ub, T, za), e.P(ub, T, zb_), e.P(ua, T, zb_)], mi, normal=-e.N)
    for a, b, zb, zt in rects:
        if zb > z0 + 1e-4:
            p.face([e.P(a, 0, zb), e.P(b, 0, zb), e.P(b, T, zb), e.P(a, T, zb)], m_rev, normal=(0, 0, 1))
        p.face([e.P(a, 0, zt), e.P(b, 0, zt), e.P(b, T, zt), e.P(a, T, zt)], m_rev, normal=(0, 0, -1))
        p.face([e.P(a, 0, zb), e.P(a, T, zb), e.P(a, T, zt), e.P(a, 0, zt)], m_rev, normal=e.D)
        p.face([e.P(b, 0, zb), e.P(b, T, zb), e.P(b, T, zt), e.P(b, 0, zt)], m_rev, normal=-e.D)
    if top:
        p.face([e.P(u0, 0, z1), e.P(u1, 0, z1), e.P(u1, T, z1), e.P(u0, T, z1)], m_out, normal=(0, 0, 1))
    if bottom:
        p.face([e.P(u0, 0, z0), e.P(u1, 0, z0), e.P(u1, T, z0), e.P(u0, T, z0)], m_in, normal=(0, 0, -1))
    for which, mat, za, zb_ in ends:
        uu = u0 if which == 0 else u1
        p.face([e.P(uu, 0, za), e.P(uu, T, za), e.P(uu, T, zb_), e.P(uu, 0, zb_)], mat,
               normal=(-e.D if which == 0 else e.D))


def fbox(p, e, u0, u1, z0, z1, d0, d1, mat):
    """box in an edge frame: u0..u1 along, z0..z1 up, depth d0..d1 inward"""
    if u1 < u0:
        u0, u1 = u1, u0
    obox(p, mat, e.P(u0, d0, z0), e.D, Vector((0, 0, 1)), -e.N, u1 - u0, z1 - z0, d1 - d0)


def glazing(pg, pf, e, w0, w1, bands, hbars=(), spandrels=(), g=G_CW, mull=0.06, mdep=0.10,
            fin=(0.10, 0.15), glass=None, doors=(), frame=None):
    """Glazing unit in a wall opening. bands = [(zb, zt, lites, fins)]: vertical mullions per band;
    hbars = [(z, h)] horizontal bars; spandrels = [(za, zb)] opaque panels; doors = [(wa, wb, zt)]."""
    a, b = sorted((e.u(w0), e.u(w1)))
    zlo = min(bd[0] for bd in bands)
    zhi = max(bd[1] for bd in bands)
    F = frame or MAT["frame"]
    pg.face([e.P(a, g, zlo), e.P(b, g, zlo), e.P(b, g, zhi), e.P(a, g, zhi)], glass or MAT["glass"], normal=e.N)
    d0, d1 = g - mdep / 2, g + mdep / 2
    fbox(pf, e, a, a + mull, zlo, zhi, d0, d1, F)
    fbox(pf, e, b - mull, b, zlo, zhi, d0, d1, F)
    fbox(pf, e, a, b, zlo, zlo + mull, d0, d1, F)
    fbox(pf, e, a, b, zhi - mull, zhi, d0, d1, F)
    for zb_, zt_, n, fins in bands:
        for k in range(1, n):
            uc = a + (b - a) * k / n
            fbox(pf, e, uc - mull / 2, uc + mull / 2, zb_, zt_, d0, d1, F)
            if fins:
                fbox(pf, e, uc - fin[0] / 2, uc + fin[0] / 2, zb_, zt_, d0 - fin[1], d0, F)
    for z, h in hbars:
        fbox(pf, e, a, b, z - h / 2, z + h / 2, d0, d1, F)
    for za, zb_ in spandrels:
        fbox(pf, e, a + mull, b - mull, za, zb_, g - 0.03, g + 0.06, MAT["spandrel"])
    for wa, wb, zt in doors:
        ua, ub = sorted((e.u(wa), e.u(wb)))
        for uu in (ua, (ua + ub) / 2, ub):
            fbox(pf, e, uu - 0.05, uu + 0.05, zlo, zt, d0 - 0.02, d1 + 0.02, F)
        fbox(pf, e, ua, ub, zt - 0.06, zt + 0.06, d0 - 0.02, d1 + 0.02, F)
        fbox(pf, e, ua, ub, zlo, zlo + 0.14, d0 - 0.02, d1 + 0.02, F)
        for uu in ((ua + ub) / 2 - 0.12, (ua + ub) / 2 + 0.12):
            fbox(pf, e, uu - 0.016, uu + 0.016, 0.85, 1.95, d0 - 0.07, d0 - 0.02, MAT["sill"])
    return a, b


def offset_in(pts, dists, closed=True, s=None):
    """offset each edge i inward by dists[i] (miter joins); s = +1 ccw, -1 cw (default from area)"""
    n = len(pts)
    m = n if closed else n - 1
    if s is None:
        s = -1.0 if area2(pts) < 0 else 1.0
    lines = []
    for i in range(m):
        a = Vector((pts[i][0], pts[i][1], 0))
        b = Vector((pts[(i + 1) % n][0], pts[(i + 1) % n][1], 0))
        dv = (b - a).normalized()
        nin = Vector((-dv.y, dv.x, 0)) * s
        lines.append((a + nin * dists[i], dv))
    out = []
    for i in range(n):
        if not closed and i == 0:
            out.append((lines[0][0].x, lines[0][0].y))
            continue
        if not closed and i == n - 1:
            p_, d_ = lines[-1]
            q = p_ + d_ * (Vector((pts[-1][0], pts[-1][1], 0)) - p_).dot(d_)
            out.append((q.x, q.y))
            continue
        p1, d1 = lines[(i - 1) % m]
        p2, d2 = lines[i % m]
        den = d1.x * d2.y - d1.y * d2.x
        if abs(den) < 1e-9:
            q = p2
        else:
            t = ((p2.x - p1.x) * d2.y - (p2.y - p1.y) * d2.x) / den
            q = p1 + d1 * t
        out.append((q.x, q.y))
    return out


def coping(p, pts, closed, T_, z, s=-1.0, h=0.09, over=0.04):
    n = len(pts)
    m = n if closed else n - 1
    o = offset_in(pts, [-over] * m, closed, s)
    Ts = list(T_) if isinstance(T_, (list, tuple)) else [T_] * m     # one depth, or one per edge
    q = offset_in(pts, [t + over for t in Ts], closed, s)
    mat = MAT["coping"]
    for k in range(m):
        k2 = (k + 1) % n
        A, B, C, D = o[k], o[k2], q[k2], q[k]
        dx, dy = pts[k2][0] - pts[k][0], pts[k2][1] - pts[k][1]
        nout = (dy * s, -dx * s, 0)
        p.face([(A[0], A[1], z + h), (B[0], B[1], z + h), (C[0], C[1], z + h), (D[0], D[1], z + h)], mat, normal=(0, 0, 1))
        p.face([(A[0], A[1], z), (B[0], B[1], z), (C[0], C[1], z), (D[0], D[1], z)], mat, normal=(0, 0, -1))
        p.face([(A[0], A[1], z), (B[0], B[1], z), (B[0], B[1], z + h), (A[0], A[1], z + h)], mat, normal=nout)
        p.face([(D[0], D[1], z), (C[0], C[1], z), (C[0], C[1], z + h), (D[0], D[1], z + h)], mat,
               normal=(-nout[0], -nout[1], 0))
    if not closed:
        for k, sg in ((0, -1), (n - 1, 1)):
            A, D = o[k], q[k]
            j = 1 if k == 0 else n - 2
            dv = (pts[k][0] - pts[j][0], pts[k][1] - pts[j][1], 0)
            p.face([(A[0], A[1], z), (D[0], D[1], z), (D[0], D[1], z + h), (A[0], A[1], z + h)], mat, normal=dv)


def strips(poly, extra_y=()):
    # Between successive vertex heights the boundary edges are linear. Intersect
    # them in pairs to avoid clipping a concave ring into a self-crossing n-gon.
    ys = sorted({p[1] for p in poly}.union(extra_y))
    out = []
    for y0, y1 in zip(ys, ys[1:]):
        ym = (y0 + y1) / 2
        crossings = []
        for (x, y), (xx, yy) in zip(poly, poly[1:] + poly[:1]):
            if min(y, yy) < ym < max(y, yy):
                slope = (xx - x) / (yy - y)
                crossings.append((x + (ym-y)*slope, x + (y0-y)*slope, x + (y1-y)*slope))
        crossings.sort()
        assert len(crossings) % 2 == 0
        for left, right in zip(crossings[::2], crossings[1::2]):
            out.append([(left[1], y0), (right[1], y0), (right[2], y1), (left[2], y1)])
    assert abs(sum(area2(q) for q in out) - abs(area2(poly))) < 1e-4
    return out


def rect_minus(poly, holes):
    pieces = [poly]
    for hx0, hx1, hy0, hy1 in holes:
        nxt = []
        for q in pieces:
            for c in (dict(x1=hx0), dict(x0=hx1), dict(x0=hx0, x1=hx1, y1=hy0), dict(x0=hx0, x1=hx1, y0=hy1)):
                r = clip_box(q, **c)
                if r:
                    nxt.append(r)
        pieces = nxt
    return pieces


# ---------------------------------------------------------------- exterior
MAIN_NAMES = ["north E", "east N", "east N notch return N", "east N notch back", "east N notch return S",
              "east M", "east S notch return N", "east S notch back", "east S notch return S", "east S",
              "south party wall", "west S", "west S notch return S", "west S notch back", "west S notch return N",
              "west M", "west N notch return S", "west N notch back", "west N notch return N", "west N",
              "NW brick corner", "north over projection"]
PJ_NAMES = ["projection west", "NW pier north", "NW pier return", "meeting-room front", "front step",
            "entry front", "entry jog", "NE pier face", "NE pier return", "NE pier north", "projection east"]
EAST_NB = (3, 7)     # MAIN edges "east N notch back", "east S notch back"


def main_t():
    """wall depth per MAIN edge: T, except the thin east notch backs (T_NB, glazing on the ring line)"""
    return [T_NB if i in EAST_NB else T for i in range(len(MAIN))]


WEST_BAYS = [  # (main edge index, bay y0, y1, lites, mid-bay column y)
    (11, -26.7, -15.4, 8, -22.4625),
    (15, -2.4, 8.3, 7, 2.186),
    (19, 21.5, 32.4, 7, 26.171),
]
EAST_FLOORS = [(0.75, 3.6), (5.1, 7.5), (9.1, 11.5), (13.1, 15.5), (16.8, 19.2)]
EAST_N_WIN = [(14.5, 16.6), (17.5, 19.8), (21.0, 22.7), (23.6, 25.6)]
EAST_N_STAIR = (30.0, 31.8)              # L2-L5 stair windows
EAST_N_EGRESS = (30.80, 31.85)           # L1 stair egress door in place of the stair window
EAST_M_C = [7.3, 4.1, 0.85, -2.3, -5.2, -8.2]   # L2-L5 window centres
EAST_M_L1_WIN = [(-8.9, -7.1), (3.2, 5.0), (6.3, 8.2)]
EAST_M_OH = (-3.20, 0.30)                # one flush 3.5 m overhead door
EAST_M_SD = (0.65, 1.60)                 # service door
EAST_S_C = [-16.75, -20.05, -23.2, -26.4, -29.6, -32.6]


def spandrel_bands(levels):
    return [(lv - 0.40, lv + 0.10) for lv in levels]


def build_exterior():
    E = chain_edges(MAIN, MAIN_NAMES, main_t(), closed=True)
    PE = chain_edges(PJ, PJ_NAMES, T_PJ, closed=False)
    shell = part(SHELL_NAME)
    pj = part("Exterior | NW projection brick walls")
    pg = part("Exterior | curtain wall and window glass")
    pf = part("Exterior | mullions, fins, transoms and spandrels")
    ops = {i: [] for i in range(len(E))}

    # west: tall glazed bays (L1 storefront + L2-L4 finned bay) and the L5 ribbon
    for ei, y0, y1, n, _c in WEST_BAYS:
        e = E[ei]
        ops[ei] += [(y0, y1, 0.67, 15.01), (y0, y1, 16.56, 19.13)]
        # L1 storefront (sill 0.67, transoms 2.19/2.79), fascia 4.10-4.57, L2-L4 finned bay with
        # transoms 6.70/8.52/10.76/13.03 and spandrels over the floor lines (research 2042dca8)
        # r03: the L1 storefront mullions line up 1:1 with the L2-L4 fins (ennead_exterior_0007, review r02)
        glazing(pg, pf, e, y0, y1, [(0.67, 4.10, n, False), (4.57, 15.01, n, True)],
                hbars=[(2.19, 0.06), (2.79, 0.06), (4.335, 0.47), (6.70, 0.06), (8.52, 0.06),
                       (10.76, 0.06), (13.03, 0.06)],
                spandrels=[(6.70, 8.52), (10.76, 13.03)])
        glazing(pg, pf, e, y0, y1, [(16.56, 19.13, n, False)], hbars=[(17.15, 0.05)], mdep=0.14)
    # notch slots: full-height glazing behind the notches (west 3 lites, east 4 lites); all four
    # are double-height at L1-L2 (no spandrel at 4.4; the east L2 slabs stop short, see L2_VOIDS);
    # the east notch-back glass sits on the ring line (G_NB, research 3777ce19), the west keeps G_CW
    for ei, n in ((13, 3), (17, 3), (3, 4), (7, 4)):
        e = E[ei]
        w0, w1 = sorted((e.a.y, e.b.y))
        w0, w1 = w0 + 0.25, w1 - 0.25
        ops[ei].append((w0, w1, 0.3, 19.6))
        glazing(pg, pf, e, w0, w1, [(0.3, 19.6, n, False)], hbars=[(2.9, 0.06)],
                spandrels=spandrel_bands([8.4, 12.4, 16.2]), g=G_NB if ei in EAST_NB else G_CW,
                frame=MAT["frame_int"] if ei in EAST_NB else MAT["frame"])
    # steel shelf angles in the west brick (8.02 and 12.17), outside the glazed bays
    psa = part("Exterior | west brick shelf angles")
    for ei in (11, 12, 14, 15, 16, 18, 19):
        e = E[ei]
        segs = [(0.02, e.L - 0.02)]
        for bi, y0, y1, _n, _c in WEST_BAYS:
            if bi == ei:
                a, b = sorted((e.u(y0), e.u(y1)))
                segs = [(s0, min(s1, a)) for s0, s1 in segs if s0 < a] + \
                       [(max(s0, b), s1) for s0, s1 in segs if s1 > b]
        for z in (8.02, 12.17):
            for s0, s1 in segs:
                if s1 - s0 > 0.05:
                    # r03: thin, nearly flush, painted to the brick (review r02: too bold)
                    fbox(psa, e, s0, s1, z - 0.0125, z + 0.0125, -0.004, 0.02, MAT["shelf"])
    # east punched windows, 2 x 2 lites, metal sills
    def punched(e, w0, w1, zs, zh):
        ops[E.index(e)].append((w0, w1, zs, zh))
        a, b = glazing(pg, pf, e, w0, w1, [(zs, zh, 2, False)], hbars=[((zs + zh) / 2 + 0.25, 0.06)],
                       g=G_PW, mull=0.07, mdep=0.10)
        fbox(pf, e, a - 0.05, b + 0.05, zs - 0.05, zs + 0.012, -0.05, G_PW - 0.05, MAT["sill"])
    for li, (zs, zh) in enumerate(EAST_FLOORS):
        for w0, w1 in EAST_N_WIN + ([EAST_N_STAIR] if li > 0 else []):
            punched(E[1], w0, w1, zs, zh)
        for w0, w1 in (EAST_M_L1_WIN if li == 0 else [(c - 1.0, c + 1.0) for c in EAST_M_C]):
            punched(E[5], w0, w1, zs, zh)
        for c in EAST_S_C:
            punched(E[9], c - 1.05, c + 1.05, zs, zh)
    # east L1 service entrance under the canopy: one flush 3.5 m overhead door and a service door;
    # the NE stair's L1 egress door on the east N face (research 2042dca8)
    po = part("Exterior | east service overhead door and doors")
    e = E[5]
    ops[5].append((EAST_M_OH[0], EAST_M_OH[1], 0.0, 3.4))
    a, b = sorted((e.u(EAST_M_OH[0]), e.u(EAST_M_OH[1])))
    fbox(po, e, a, b, 0.0, 3.4, 0.16, 0.22, MAT["ohdoor"])
    for k in range(1, 7):
        z = k * 3.4 / 7
        fbox(po, e, a, b, z - 0.008, z + 0.008, 0.155, 0.16, MAT["frame"])
    fbox(po, e, a - 0.06, a + 0.04, 0.0, 3.45, 0.10, 0.24, MAT["canopy"])
    fbox(po, e, b - 0.04, b + 0.06, 0.0, 3.45, 0.10, 0.24, MAT["canopy"])
    fbox(po, e, a, b, 3.36, 3.45, 0.10, 0.24, MAT["canopy"])

    def solid_door(ei, w0, w1, zt):
        ed = E[ei]
        ops[ei].append((w0, w1, 0.0, zt))
        ua, ub = sorted((ed.u(w0), ed.u(w1)))
        fbox(po, ed, ua, ua + 0.06, 0.0, zt, 0.12, 0.24, MAT["frame"])
        fbox(po, ed, ub - 0.06, ub, 0.0, zt, 0.12, 0.24, MAT["frame"])
        fbox(po, ed, ua + 0.06, ub - 0.06, zt - 0.06, zt, 0.12, 0.24, MAT["frame"])
        fbox(po, ed, ua + 0.06, ub - 0.06, 0.0, zt - 0.06, 0.17, 0.215, MAT["canopy"])
        fbox(po, ed, ub - 0.22, ub - 0.19, 0.90, 1.20, 0.13, 0.17, MAT["sill"])
    solid_door(5, EAST_M_SD[0], EAST_M_SD[1], 2.25)
    solid_door(1, EAST_N_EGRESS[0], EAST_N_EGRESS[1], 2.25)
    # ECN cam68, 2023-06-20. A recessed, five-window shaft with corbelled
    # brick between floors. The photographed gap above the metal hood is glazed.
    e = E[0]
    pnb = part("Exterior | north shaft relief brick")
    for bottom, top in ((.6,2.79), (4.63,6.72), (8.67,10.78), (12.68,14.82), (16.70,18.95)):
        ops[0].append((12.60,15.75,bottom,top))
        glazing(pg,pf,e,12.60,15.75,[(bottom,top,2,False)],g=.24,glass=MAT["vision"])
        a,b = sorted((e.u(12.60),e.u(15.75)))
        fbox(pnb,e,a,b,bottom-.05,bottom,-.055,.24,MAT["sill"])
        for row in range(1, int((min(top+1.65,PARAPET)-top)/.135)):
            z = top + row*.135
            for j in range(7):
                u = a+.025+(row%2)*.16+j*.416
                fbox(pnb,e,u,u+.198,z,z+.067,-.048,0,MAT["brick"])
    e = E[21]
    ops[21].append((-2.30,8.33,8.48,19.13))
    glazing(pg,pf,e,-2.30,8.33,[(8.48,19.13,7,False)],
            hbars=[(z,.055) for z in (9.02,10.76,12.85,14.93,17.06)],
            spandrels=[(10.79,12.82),(14.96,17.03)],glass=MAT["vision"])

    # main walls (the wall over the projection starts on a painted transfer beam at 7.4)
    for i, e in enumerate(E):
        if i == 21:
            wall(shell, e, 7.4, PJ_ROOF, [], m_out=MAT["wall"], bottom=True, top=False)
            wall(shell, e, PJ_ROOF, PARAPET, ops[i], z_roof=ROOF)
            continue
        ends = ()
        if i == 20:
            ends = [(1, MAT["wall"], 0.0, 7.4)]
        if i == 0:
            ends = [(0, MAT["wall"], 0.0, 7.4)]
        wall(shell, e, 0.0, PARAPET, ops[i], z_roof=ROOF, ends=ends)
    coping(part("Exterior | parapet coping"), MAIN, True, main_t(), PARAPET, h=0.32)

    # Projecting entrance. Preserve surveyed steps in plan under the metal returns.
    pops = {i: [] for i in range(len(PE))}
    pops[3].append((-1.94,2.25,.42,8.32))
    glazing(pg,pf,PE[3],-1.94,2.25,[(.42,8.32,3,False)],
            hbars=[(z,.06) for z in (2.38,4.08,6.52,7.46)], g=.13,glass=MAT["vision"])
    pops[5].append((2.33,7.00,0,8.32))
    glazing(pg,pf,PE[5],2.33,7.00,[(0,3.12,1,False),(3.12,8.32,3,False)],
            hbars=[(z,.065) for z in (3.12,4.08,6.52,7.46)], g=.10,
            doors=[(3.10,4.98,2.4),(5.02,6.90,2.4)],glass=MAT["vision"])
    for i, e in enumerate(PE):
        wall(pj,e,0,PJ_TOP,pops[i],m_out=MAT["silver"],m_rev=MAT["silver"],z_roof=PJ_ROOF)
    trim = part("Exterior | northwest silver entrance surround")
    for x0,x1 in ((-2.33,-2.03),(7.99,8.395)):
        box(trim,MAT["silver"],x0,35.70,0,x1,35.73,8.34)
        for z in (1.2,2.4,3.6,4.8,6.0,7.2,8.32):
            box(trim,MAT["sill"],x0,35.73,z,x1,35.734,z+.018)
    box(trim,MAT["silver"],-2.33,35.41,8.32,8.395,35.73,8.90)
    box(trim,MAT["silver"],-1.94,35.25,8.30,2.29,35.41,8.33)
    box(trim,MAT["silver"],2.29,35.02,8.30,7.87,35.41,8.33)
    for x in (1.12,4.60):
        box(trim,MAT["frame"],x,35.73,8.32,x+.018,35.734,8.90)
    for x in (2.80,7.0):
        box(trim,MAT["frame"],x,35.09,0,x+.13,35.66,3.30)
    box(trim,MAT["canopy"],2.80,35.09,3.30,7.13,35.67,3.49)
    box(trim,MAT["frame"],2.80,35.64,3.49,7.13,35.67,3.80)
    coping(part("Exterior | parapet coping"),PJ,False,T_PJ,PJ_TOP)
    pr = part("Roof | NW projection roof")
    proj_in = [(-2.05, 32.81), (8.12, 32.85), (8.12, 34.89), (7.04, 34.89), (7.04, 34.78), (2.28, 34.78),
               (2.28, 35.09), (-2.05, 35.09)]
    prism(pr, MAT["silver"], proj_in, PJ_ROOF - SLAB, PJ_ROOF, mat_bottom=MAT["ceiling"], mat_side=MAT["silver"])

    # east service canopy (x 21.90-24.65, y -3.85..2.80, 4.10-4.40; research 2042dca8), posts, bollards
    pc = part("Exterior | east service canopy")
    x0 = E[5].a.x
    box(pc, MAT["canopy"], x0, -3.85, 4.10, 24.65, 2.80, 4.40)
    for yy in (-3.55, 2.50):
        box(pc, MAT["canopy"], 24.30, yy - 0.08, 0.0, 24.46, yy + 0.08, 4.10)
    pb = part("Exterior | bollards")
    for yy in (-4.5, -5.2, -5.9, -6.5):
        cyl(pb, MAT["bollard"], (22.7, yy, 0.0), (22.7, yy, 1.0), 0.11, seg=12)

    # roof equipment (aerial z20 trace by the research lead, 2042dca8; heights estimated)
    pd = part("Roof | lab exhaust duct trunk, branch and north manifold")
    r_t, zc_t = 0.45, ROOF + 1.30          # N-S trunk x -0.40..0.50, top 1.75 above the deck
    # r03: the trunk jogs east near its south end and runs on to the south parapet (ortho, review r02)
    cyl(pd, MAT["duct"], (0.05, 21.40, zc_t), (0.05, -29.20, zc_t), r_t, seg=16)
    cyl(pd, MAT["duct"], (0.05, -29.20, zc_t), (0.85, -30.40, zc_t), r_t, seg=16)
    cyl(pd, MAT["duct"], (0.85, -30.40, zc_t), (0.85, -33.30, zc_t), r_t, seg=16)
    for yj, xj in ((-29.20, 0.05), (-30.40, 0.85)):
        cyl(pd, MAT["duct"], (xj, yj - 0.01, zc_t), (xj, yj + 0.01, zc_t), r_t + 0.03, seg=16)
    y = 21.0
    while y > -29.0:
        box(pd, MAT["steel"], -0.40, y - 0.06, ROOF, 0.50, y + 0.06, zc_t - r_t)
        y -= 3.0
    for y in (-31.0, -32.9):
        box(pd, MAT["steel"], 0.40, y - 0.06, ROOF, 1.30, y + 0.06, zc_t - r_t)
    cyl(pd, MAT["duct"], (0.40, -2.35, zc_t - 0.10), (2.20, -3.45, zc_t - 0.10), 0.32, seg=16)
    cyl(pd, MAT["duct"], (2.20, -3.45, ROOF + 0.25), (2.20, -3.45, zc_t + r_t + 0.15), 0.34, seg=16)
    box(pd, MAT["steel"], 1.80, -3.85, ROOF, 2.60, -3.05, ROOF + 0.25)
    for (ya, yb, xa, xb, top) in ((24.6, 25.2, -3.7, -0.3, 2.5), (22.9, 23.7, -3.7, 4.9, 2.3),
                                  (21.8, 22.4, -3.7, 2.3, 2.1), (20.9, 21.5, -3.7, 0.0, 1.9)):
        r = (yb - ya) / 2
        yc_, zc = (ya + yb) / 2, ROOF + top - r
        cyl(pd, MAT["duct"], (xa, yc_, zc), (xb, yc_, zc), r, seg=16)
        x = xa + 0.5
        while x < xb - 0.2:
            box(pd, MAT["steel"], x - 0.06, ya, ROOF, x + 0.06, yb, zc - r)
            x += 2.2
    ph = part("Roof | west lab exhaust hoods")
    box(ph, MAT["steel"], -3.50, -27.90, ROOF, -0.40, -25.60, ROOF + 0.45)
    for xa, xb in ((-3.30, -2.10), (-1.80, -0.60)):
        box(ph, MAT["duct"], xa, -27.65, ROOF + 0.45, xb, -25.85, ROOF + 1.30)
        box(ph, MAT["steel"], xa - 0.08, -27.73, ROOF + 1.30, xb + 0.08, -25.77, ROOF + 1.38)
    # r03: a white perimeter curb/screen enclosure (open top) with the units inside it (ortho shows a
    # pale-rimmed rectangle with darker equipment within; heights estimated)
    pm = part("Roof | south mechanical enclosure, white screen with units")
    ex0, ey0, ex1, ey1, eh, et = 1.35, -33.25, 10.45, -27.65, 1.90, 0.12
    box(pm, MAT["curb"], ex0, ey0, ROOF, ex1, ey0 + et, ROOF + eh)
    box(pm, MAT["curb"], ex0, ey1 - et, ROOF, ex1, ey1, ROOF + eh)
    box(pm, MAT["curb"], ex0, ey0 + et, ROOF, ex0 + et, ey1 - et, ROOF + eh)
    box(pm, MAT["curb"], ex1 - et, ey0 + et, ROOF, ex1, ey1 - et, ROOF + eh)
    box(pm, MAT["concrete"], ex0 + et, ey0 + et, ROOF, ex1 - et, ey1 - et, ROOF + 0.15)
    for ua, ub in ((1.85, 5.55), (6.25, 9.95)):
        box(pm, MAT["ahu"], ua, -32.55, ROOF + 0.15, ub, -28.35, ROOF + 1.55)
        for k in range(4):
            z = ROOF + 0.45 + 0.24 * k
            box(pm, MAT["screen"], ua - 0.02, -32.57, z, ub + 0.02, -28.33, z + 0.04)
        cyl(pm, MAT["steel"], ((ua + ub) / 2, -30.45, ROOF + 1.55), ((ua + ub) / 2, -30.45, ROOF + 1.75), 0.70,
            seg=20)
    ps = part("Roof | south-east corner box on the parapet line (estimate)")
    box(ps, MAT["ahu"], 17.30, -34.03, ROOF, 21.48, -32.00, ROOF + 1.80)
    box(ps, MAT["coping"], 17.27, -34.06, ROOF + 1.80, 21.51, -31.97, ROOF + 1.86)
    pk = part("Roof | cricket and valley strips")
    bays = [(-33.5, -17.0), (-17.0, 0.0), (0.0, 16.0), (16.0, 32.2)]
    for y0, y1 in bays:
        for (ax_, ay_, bx_, by_) in ((-2.1, y0, 19.6, y1), (-2.1, y1, 19.6, y0)):
            bar(pk, MAT["cricket"], (ax_, ay_, ROOF + 0.008), (bx_, by_, ROOF + 0.008), 0.14, 0.016)
    return E, PE


def build_letters(asset_root, coll):
    cu = bpy.data.curves.new("LMBS letters", "FONT")
    cu.body = "LAMBERTUS HALL"
    cu.size = 0.40
    cu.extrude = 0.012
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    tmp = bpy.data.objects.new("tmp letters", cu)
    bpy.context.scene.collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    # measured sign: 3.63 m x 0.294 m, z 2.37-2.66, y -34.05..-30.42 (research 2042dca8)
    me.transform(Matrix.Diagonal((3.63 / w, 0.294 / h, 1.0, 1.0)) @ Matrix.Translation((-cx, -cy, 0.0)))
    # Face north (+Y), with baseline toward -X when seen from the walkway.
    front = me.copy()
    front.transform(Matrix((( -1,0,0,4.96),(0,0,1,35.68),(0,1,0,3.61),(0,0,0,1))))
    front.materials.append(MATS[MAT["rail_white"]])
    sign = bpy.data.objects.new("Exterior | north entry raised lettering", front)
    coll.objects.link(sign)
    sign.parent = asset_root
    yc = -32.235
    e = Edge(V[27], V[28], "w", T)
    xf = e.a.x + (e.b.x - e.a.x) * (yc - e.a.y) / (e.b.y - e.a.y)
    R = Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    M_ = Matrix.Translation((xf - 0.012 - 0.006, yc, 2.515)) @ R
    me.transform(M_)
    me.name = "Exterior | LAMBERTUS HALL letters"
    me.materials.clear()
    me.materials.append(MATS[MAT["letters"]])
    ob = bpy.data.objects.new("Exterior | LAMBERTUS HALL letters", me)
    coll.objects.link(ob)
    ob.parent = asset_root
    return ob


# ---------------------------------------------------------------- interior helpers
# Layout: research/second_pass/buildings/lambertus_hall/interior_layout.md (plan-derived where
# public floor plans show it, otherwise labelled estimates). Partitions meet the exterior only
# on mullions, piers or solid brick.
PROTOS = {}
PROTO_ORDER = []
INST = []            # (proto name, object name, (x, y, z), rot_z radians)


def proto(name):
    p = PROTOS.get(name)
    if p is None:
        p = PROTOS[name] = Part(name)
        PROTO_ORDER.append(name)
    return p


def place(pr, name, x, y, z, rot=0.0):
    INST.append((pr, name, (round(x, 4), round(y, 4), round(z, 4)), rot))


def abox(p, mat, axis, c, s0, s1, z0, z1, t):
    """axis-aligned box: 'x' runs along x at y = c, 'y' runs along y at x = c; thickness t"""
    if axis == "x":
        box(p, mat, s0, c - t / 2, z0, s1, c + t / 2, z1)
    else:
        box(p, mat, c - t / 2, s0, z0, c + t / 2, s1, z1)


def pwall(p, axis, c, a0, a1, z0, z1, t=0.14, mat=None, doors=(), dh=2.2):
    """solid partition with door openings doors = [(d0, d1)] (header above dh)"""
    mat = mat or MAT["wall"]
    s = a0
    for d0, d1 in sorted(doors):
        DOORS.append((axis, c, d0, d1, z0))
        abox(p, mat, axis, c, s, d0, z0, z1, t)
        abox(p, mat, axis, c, d0, d1, z0 + dh, z1, t)
        s = d1
    abox(p, mat, axis, c, s, a1, z0, z1, t)


def gpart(pg, pf, axis, c, a0, a1, z0, z1, step=1.5, base=0.0, doors=(), dh=2.2, bmat=None, frame=None):
    """glass partition: one glass plane, frame rails, mullions every ~step, optional solid base
    r03: clear-anodised mullions by default (review r02); the north lobby keeps black frames"""
    F = frame or MAT["frame_int"]
    zg = z0 + base
    if axis == "x":
        pg.face([(a0, c, zg), (a1, c, zg), (a1, c, z1), (a0, c, z1)], MAT["glass_int"])
    else:
        pg.face([(c, a0, zg), (c, a1, zg), (c, a1, z1), (c, a0, z1)], MAT["glass_int"])
    n = max(1, int(round((a1 - a0) / step)))
    for k in range(n + 1):
        s = a0 + (a1 - a0) * k / n
        abox(pf, F, axis, c, max(a0, s - 0.025), min(a1, s + 0.025), z0, z1, 0.07)
    abox(pf, F, axis, c, a0, a1, z1 - 0.05, z1, 0.07)
    abox(pf, F, axis, c, a0, a1, zg, zg + 0.05, 0.07)
    if base > 0:
        s = a0
        for d0, d1 in sorted(doors):
            abox(pf, bmat or MAT["wood"], axis, c, s, d0, z0, zg, 0.10)
            s = d1
        abox(pf, bmat or MAT["wood"], axis, c, s, a1, z0, zg, 0.10)
    for d0, d1 in doors:
        DOORS.append((axis, c, d0, d1, z0))
        for s in (d0, d1):
            abox(pf, F, axis, c, s - 0.04, s + 0.04, z0, z0 + dh, 0.09)
        abox(pf, F, axis, c, d0, d1, z0 + dh - 0.05, z0 + dh, 0.09)


def carpet(p, x0, x1, y0, y1, z):
    p.face([(x0, y0, z + 0.006), (x1, y0, z + 0.006), (x1, y1, z + 0.006), (x0, y1, z + 0.006)],
           MAT["carpet"], normal=(0, 0, 1))


def fixtures(p, x0, x1, y0, y1, z, dx=2.6, dy=3.2, L=1.2, w=0.16, along="y"):
    """grid of linear LED fixtures hanging just below the ceiling at z (top face omitted)"""
    nx = max(1, int((x1 - x0) // dx))
    ny = max(1, int((y1 - y0) // dy))
    for i in range(nx):
        cx = x0 + (x1 - x0) * (i + 0.5) / nx
        for j in range(ny):
            cy = y0 + (y1 - y0) * (j + 0.5) / ny
            if along == "y":
                box(p, MAT["led"], cx - w / 2, cy - L / 2, z - 0.06, cx + w / 2, cy + L / 2, z - 0.01, skip=("+z",))
            else:
                box(p, MAT["led"], cx - L / 2, cy - w / 2, z - 0.06, cx + L / 2, cy + w / 2, z - 0.01, skip=("+z",))


def grid_place(pr, name, x0, x1, y0, y1, z, nx, ny, rot=0.0):
    k = 0
    for i in range(nx):
        for j in range(ny):
            k += 1
            place(pr, "%s %02d" % (name, k), x0 + (x1 - x0) * (i + 0.5) / nx, y0 + (y1 - y0) * (j + 0.5) / ny, z, rot)


# ---------------------------------------------------------------- slabs, roof deck
STAIR_HOLE = (16.6, 20.1, 26.0, 30.8)
L2_VOIDS = [(-99.0, 10.6, -27.6, 26.4), (-99.0, 8.10, 26.4, 99.0),  # high bay; north lobby (edge in the box fascia)
            (XV, 99.0, -15.13, -9.77), (XV, 99.0, 8.77, 14.08)]   # east notch alcoves (corridor steps to XV)


def build_slabs(IN):
    S = strips(IN, [26.0, 30.8, 26.4, -27.6])
    pf = part("Interior | L1 floor")
    for q in S:
        prism(pf, MAT["floor"], q, 0.0, 0.0, bottom=False, sides=False)
    for i in (1, 2, 3, 4):
        holes = (L2_VOIDS if i == 1 else []) + [STAIR_HOLE]
        p = part("Interior | L%d floor slab" % (i + 1))
        for q in S:
            for r in rect_minus(q, holes):
                prism(p, MAT["floor"], r, LV[i] - SLAB, LV[i], mat_bottom=MAT["ceiling"], mat_side=MAT["ceiling"])
    prism(part("Roof | main roof deck"), MAT["membrane"], IN, ROOF - SLAB, ROOF,
          mat_bottom=MAT["ceiling"], mat_side=MAT["ceiling"])


# ---------------------------------------------------------------- NW projection interior
def build_projection_interior(IN):
    a, b = IN[21], IN[0]

    def ys(x):   # inner line of the wall over the projection (edge 21)
        return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])

    pf = part("Interior | L1 floor")
    poly = [(-2.05, ys(-2.05)), (8.12, ys(8.12)), (8.12, 34.89), (7.04, 34.89), (7.04, 34.78), (2.28, 34.78),
            (2.28, 35.09), (-2.05, 35.09)]
    prism(pf, MAT["floor"], poly, 0.0, 0.0, bottom=False, sides=False)
    pg = part("Interior | glass partitions")
    pfr = part("Interior | partition frames and bases")
    pm = part("Interior | NW projection meeting room and airlock")
    # meeting room behind the west storefront (plan: ceiling ~3.75 m, open void above)
    gpart(pg, pfr, "x", 32.80, -2.03, 2.10, 0.0, 3.75, step=1.4, doors=[(0.85, 1.85)], frame=MAT["frame"])
    box(pm, MAT["wood"], 2.10, 32.80, 0.0, 2.26, 35.08, 3.75)
    box(pm, MAT["ceiling"], -2.04, 32.76, 3.75, 2.26, 35.08, 3.87)
    box(pm, MAT["wood"], -2.04, 32.76, 3.87, 2.26, 32.84, 4.05)
    place("round table, 4 seats", "Interior | projection meeting table", -0.85, 33.94, 0.0)
    carpet(part("Interior | carpet tile areas"), -2.02, 2.09, 32.86, 35.06, 0.0)
    # entry airlock: inner glass doors and a wood-slat soffit
    gpart(pg, pfr, "x", 33.50, 2.26, 7.04, 0.0, 3.0, step=1.2, doors=[(3.10, 4.98), (5.02, 6.90)],
          frame=MAT["frame"])
    x = 2.30
    while x < 7.0:
        box(pm, MAT["wood"], x, 33.50, 2.98, x + 0.07, 34.77, 3.08)
        x += 0.16
    box(pm, MAT["dark"], 2.26, 33.50, 3.08, 7.04, 34.77, 3.10)
    box(pm, MAT["wood"], 7.04, 33.50, 0.0, 8.10, 34.90, 3.10)
    lp = part("Interior | L1-L2 light fixtures")
    fixtures(lp, -2.0, 2.1, 32.9, 35.0, 3.75, dx=1.4, dy=1.1, along="x")
    fixtures(lp, -2.0, 8.0, 32.9, 34.9, PJ_ROOF - SLAB, dx=2.5, dy=2.0, along="x")


# ---------------------------------------------------------------- NE stair core
def flight(p, x0, x1, ya, yb, za, zb, rise=0.175):
    n = max(2, int(round((zb - za) / rise)))
    r = (zb - za) / n
    g = (yb - ya) / n
    prof = [(ya, za)]
    for k in range(n):
        prof.append((ya + g * k, za + r * (k + 1)))
        prof.append((ya + g * (k + 1), za + r * (k + 1)))
    prof.append((yb, zb - r - 0.17))
    prof.append((ya + g, za))
    extrude_profile(p, MAT["stair"], clean(prof), (x0, 0.0, 0.0), (0, 1, 0), (0, 0, 1), (x1 - x0, 0, 0))


def build_stair():
    ps = part("Interior | stair flight")
    pl = part("Interior | stair landing")
    pr = part("Interior | stair handrails and guards")
    pw = part("Interior | stair core walls")
    yN, yL, yM, yS = 32.40, 30.8, 27.4, 26.0
    for i in range(4):
        z0, z1 = LV[i], LV[i + 1]
        zm = (z0 + z1) / 2
        flight(ps, 16.75, 18.30, yL, yM, z0, zm)
        box(pl, MAT["stair"], 16.60, yS, zm - 0.22, 20.12, yM, zm)
        flight(ps, 18.45, 20.05, yM, yL, zm, z1)
        for xr in (18.33, 18.42):
            bar(pr, MAT["steel"], (xr, yL, z0 + 0.95), (xr, yM, zm + 0.95), 0.045)
            bar(pr, MAT["steel"], (xr, yM, zm + 0.95), (xr, yL, z1 + 0.95), 0.045)
        for yy in (yL, yM):
            box(pr, MAT["steel"], 18.35, yy - 0.02, min(z0, zm) if yy == yL else zm, 18.40, yy + 0.02,
                (z0 if yy == yL else zm) + 0.95)
    # guard at the top-floor opening
    bar(pr, MAT["steel"], (16.62, yL, LV[4] + 1.07), (18.40, yL, LV[4] + 1.07), 0.05)
    for xx in (16.65, 17.5, 18.38):
        box(pr, MAT["steel"], xx - 0.025, yL - 0.025, LV[4], xx + 0.025, yL + 0.025, LV[4] + 1.07)
    pg = part("Interior | glass partitions")
    pg.face([(16.62, yL, LV[4]), (18.38, yL, LV[4]), (18.38, yL, LV[4] + 1.0), (16.62, yL, LV[4] + 1.0)],
            MAT["glass_int"])
    for i in range(5):
        z0, z1 = LV[i], ceil_of(i)
        pwall(pw, "y", 16.54, yS, yN, z0, z1, t=0.12, doors=[(31.0, 32.1)])
        pwall(pw, "x", yS - 0.06, 16.60, 20.13, z0, z1, t=0.12)
    lp = part("Interior | stair light fixtures")
    for i in range(5):
        fixtures(lp, 16.7, 20.0, 30.9, 32.3, ceil_of(i), dx=1.6, dy=1.3, along="x")


# ---------------------------------------------------------------- floor-plan machinery
IN = []


def span(y):
    """x extent of the inner polygon IN at height-independent plan coordinate y"""
    xs = []
    n = len(IN)
    for i in range(n):
        (x0, y0), (x1, y1) = IN[i], IN[(i + 1) % n]
        if (y0 <= y < y1) or (y1 <= y < y0):
            xs.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
    return min(xs), max(xs)


def W(y):
    return span(y)[0]


def Ex(y):
    return span(y)[1]


def doors_for(breaks, w=1.0, off=0.6, min_len=2.6):
    out = []
    for a, b in zip(breaks[:-1], breaks[1:]):
        if b - a >= min_len:
            out.append((b - off - w, b - off))
    return out


# proto name, half-size x, half-size y, pitch x, pitch y
GRID = {"class": ("class table group", 1.30, 1.00, 3.3, 3.0), "office": ("desk set", 0.80, 0.75, 2.6, 2.8),
        "open": ("desk set", 0.80, 0.75, 2.2, 2.4), "lab": ("lab bench", 1.80, 0.75, 4.6, 3.3),
        "nuclab": ("lab bench", 1.80, 0.75, 4.6, 3.3), "shop": ("workbench", 1.20, 0.45, 3.4, 2.6),
        "store": ("storage rack", 1.20, 0.30, 3.0, 2.4), "bench": ("bench desks, 4 seats", 1.10, 1.17, 2.5, 2.6),
        "tlab": ("teaching lab bench", 1.80, 0.95, 4.4, 3.2)}
TILE_CEILING = ("tlab",)    # r03: rooms with an acoustic lay-in ceiling (evidence: teaching lab photo dsc6339)
CARPETED = ("class", "office", "open", "conf", "lounge", "study", "meet", "bench", "team", "huddle", "collab")
# (the L1 notch alcoves keep the corridor's grey concrete floor: bsa_n292, research 3777ce19)
ROOM_LABEL = {"tlab": "teaching lab", "alcove": "double-height notch alcove (L1-L2)"}   # names in the record
ROOMS = []           # (level, kind, x0, x1, y0, y1) for the layout record


def axis_positions(a0, a1, half, pitch, pad=0.55):
    m = half + pad
    L = a1 - a0 - 2 * m
    if L < -1e-6:                           # tolerate float noise (a room exactly one group deep)
        return []
    L = max(L, 0.0)
    n = int(L // pitch) + 1
    if n == 1:
        return [(a0 + a1) / 2]
    return [a0 + m + L * i / (n - 1) for i in range(n)]


def fill(kind, x0, x1, y0, y1, lv, side="x1", zc=None, ext=None, turn=None, pts=None):
    """furnish a room whose wall faces are x0..x1, y0..y1; side = wall for hoods (labs) or the
    teaching wall (classrooms); zc = ceiling height for fixtures (False: none); ext = "e" / "w"
    when the room's x1 / x0 side is the exterior wall (carpet then follows the wall line); turn = True
    turns grid furniture 90 degrees (False: never); pts = explicit table centres for a huddle room;
    side = "y0" puts the single desk of a small office on the south wall instead of the north wall"""
    z = LV[lv]
    ROOMS.append((lv + 1, ROOM_LABEL.get(kind, kind), round(x0, 2), round(x1, 2), round(y0, 2), round(y1, 2)))
    tag = "L%d %s" % (lv + 1, kind)
    if kind in CARPETED:
        if ext is None:
            carpet(part("Interior | carpet tile areas"), x0, x1, y0, y1, z)
        else:
            q = clip_box(IN, x0=None if ext == "w" else x0, x1=None if ext == "e" else x1, y0=y0, y1=y1)
            if q:
                part("Interior | carpet tile areas").face([(x, y, z + 0.006) for x, y in q], MAT["carpet"],
                                                          normal=(0, 0, 1))
    if zc is not False:
        fixtures(part("Interior | L%d light fixtures" % (lv + 1)), x0 + 0.4, x1 - 0.4, y0 + 0.4, y1 - 0.4,
                 ceil_of(lv) if zc is None else zc)
    if kind in TILE_CEILING:       # r03: acoustic lay-in ceiling (teaching labs, ennead_dsc6339; review r02)
        zt_ = (ceil_of(lv) if zc in (None, False) else zc) - 0.008
        q = clip_box(IN, x0=None if ext == "w" else x0, x1=None if ext == "e" else x1, y0=y0, y1=y1) \
            if ext else [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        if q:
            part("Interior | teaching lab graphite finish").face(
                [(x, y, z + .003) for x, y in q], MAT["lab_floor"], normal=(0, 0, 1))
            part("Interior | acoustic lay-in ceilings").face([(x, y, zt_) for x, y in reversed(q)],
                                                            MAT["tile_ceil"], normal=(0, 0, -1))
    gx0, gx1, gy0, gy1 = x0, x1, y0, y1
    if kind == "class" and side in ("y0", "y1"):     # teaching wall on a south / north partition
        sg = 1.0 if side == "y0" else -1.0
        yf = y0 if side == "y0" else y1
        rot = math.pi if side == "y0" else 0.0
        xm = (x0 + x1) / 2
        for c in (xm, xm - 3.0, xm + 3.0, x0 + 1.6, x1 - 2.6):
            if c - 1.0 >= x0 and c + 2.4 <= x1 and clear(lv, c + 0.7, yf + sg * 0.6, 1.7, 0.6, 0.05):
                xm = c
                break
        place("display screen", "Interior | %s display screen" % tag, xm, yf + sg * 0.045, z + 1.0, rot)
        place("teaching station", "Interior | %s teaching station" % tag, xm + 1.8, yf + sg * 0.62, z, rot)
        ya = yf + sg * 0.012
        part("Interior | classroom accent walls").face(
            [(x0 + 0.1, ya, z), (x1 - 0.1, ya, z), (x1 - 0.1, ya, z + 3.0), (x0 + 0.1, ya, z + 3.0)], MAT["accent"])
        if side == "y0":
            gy0 = y0 + 0.95
        else:
            gy1 = y1 - 0.95
    elif kind in ("class", "lab", "nuclab"):
        sg = -1.0 if side == "x1" else 1.0
        xf = x1 if side == "x1" else x0          # wall face
        off = (2.0 if x1 - x0 > 7.0 else 0.95) if kind == "class" else 1.2
        if side == "x1":
            gx1 = x1 - off
        else:
            gx0 = x0 + off
        rot = -math.pi / 2 if side == "x1" else math.pi / 2
        if kind == "class":
            ym = (y0 + y1) / 2
            for c in (ym, ym + 3.0, ym - 3.0, y0 + 1.1, y1 - 2.5):   # display + station clear of cores, doors
                if (c - 1.0 >= y0 and c + 2.4 <= y1 and clear(lv, xf + sg * 0.6, c + 0.7, 0.6, 1.7, 0.05)
                        and not door_near(xf, c + 0.7, z, 1.75)):
                    ym = c
                    break
            place("display screen", "Interior | %s display screen" % tag, xf + sg * 0.045, ym, z + 1.0, rot)
            place("teaching station", "Interior | %s teaching station" % tag,
                  xf + sg * (1.1 if x1 - x0 > 7.0 else 0.62), ym + 1.8, z, rot)
            xa = xf + sg * 0.012
            part("Interior | classroom accent walls").face(
                [(xa, y0 + 0.1, z), (xa, y1 - 0.1, z), (xa, y1 - 0.1, z + 3.0), (xa, y0 + 0.1, z + 3.0)], MAT["accent"])
        else:
            yy = y0 + 1.4
            while yy + 0.9 < y1 - 1.6:          # keep clear of the corridor door near y1
                if clear(lv, xf + sg * 0.47, yy, 0.47, 0.95) and not door_near(xf, yy, z):
                    place("fume hood", "Interior | %s fume hood" % tag, xf + sg * 0.47, yy, z, rot)
                yy += 2.2
    if kind in GRID:
        pr, hx, hy, px, py = GRID[kind]
        rot, pad = 0.0, (0.35 if kind == "bench" else 0.55)
        if turn or (turn is None and gx1 - gx0 < 2 * (hx + pad)):   # narrow room: turn the furniture 90 degrees
            hx, hy, px, py, rot, pad = hy, hx, py, px, math.pi / 2, (0.2 if kind in ("class", "bench") else 0.35)
        n = 0
        for cx in axis_positions(gx0, gx1, hx, px, pad):
            for cy in axis_positions(gy0, gy1, hy, py, pad):
                s = spot(lv, cx, cy, hx, hy, (gx0, gx1, gy0, gy1))
                if s:
                    place(pr, "Interior | %s %s" % (tag, pr), s[0], s[1], z, rot)
                    n += 1
                    if kind == "tlab":           # cord drops with reels over the instrument shelf (dsc6339)
                        pc, zt = part("Interior | teaching lab cord drops"), ceil_of(lv)
                        for d in (-0.9, 0.9):
                            qx, qy = (s[0] - 0.31, s[1] + d) if rot else (s[0] + d, s[1] + 0.31)
                            cyl(pc, MAT["cord_white"], (qx, qy, z + 1.62), (qx, qy, zt - 0.06), 0.010, seg=6)
                            box(pc, MAT["cord_white"], qx - 0.04, qy - 0.04, zt - 0.06, qx + 0.04, qy + 0.04,
                                zt - 0.012)
        if n == 0 and kind == "office":          # small office: one desk on the exterior or a cross wall
            yw, sg, r = (y0, 1.0, math.pi) if side == "y0" else (y1, -1.0, 0.0)
            if ext == "e" and clear(lv, x1 - 0.76, (y0 + y1) / 2, 0.73, 0.8, 0.05):
                place(pr, "Interior | %s %s" % (tag, pr), x1 - 0.73, (y0 + y1) / 2, z, -math.pi / 2)
            elif x1 - x0 >= 1.7 and y1 - y0 >= 1.6 and clear(lv, (x0 + x1) / 2, yw + sg * 0.76, 0.8, 0.73, 0.05):
                place(pr, "Interior | %s %s" % (tag, pr), (x0 + x1) / 2, yw + sg * 0.73, z, r)
        elif n == 0 and kind == "store" and x1 - x0 >= 2.5 and y1 - y0 >= 0.8:   # closet: one rack
            place(pr, "Interior | %s %s" % (tag, pr), (x0 + x1) / 2, y0 + 0.36, z)
    elif kind == "team":                         # team room: desks on the two long walls, a table between
        def blocked(cx, cy):                     # keep desks out of the way of a side-wall door
            return ((cx - 0.8 < x0 + 0.9 and door_near(x0, cy, z, 0.8))
                    or (cx + 0.8 > x1 - 0.9 and door_near(x1, cy, z, 0.8)))
        n = max(1, int((x1 - x0 - 0.4) // 1.6))
        for i in range(n):
            cx = x0 + (x1 - x0) * (i + 0.5) / n
            for cy, r in ((y1 - 0.73, 0.0), (y0 + 0.73, math.pi)):
                if clear(lv, cx, cy, 0.8, 0.78) and not blocked(cx, cy):
                    place("desk set", "Interior | %s desk set" % tag, cx, cy, z, r)
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        if y1 - y0 >= 5.7 and x1 - x0 >= 3.4 and clear(lv, xm, ym, 1.5, 1.06):
            place("conference table, 8 seats", "Interior | %s meeting table" % tag, xm, ym, z)
    elif kind == "huddle":                       # small meeting room: round tables for four
        if pts is None:
            pts = []
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            if min(x1 - x0, y1 - y0) >= 1.9:
                if x1 - x0 >= y1 - y0:
                    pts = [(c, ym) for c in axis_positions(x0, x1, 0.89, 2.2, 0.3)]
                else:
                    pts = [(xm, c) for c in axis_positions(y0, y1, 0.89, 2.2, 0.3)]
            elif min(x1 - x0, y1 - y0) >= 0.9:    # notch slot: a row of cafe tables for two
                for c in axis_positions(y0, y1, 0.83, 1.9, 0.3) if y1 - y0 > x1 - x0 else []:
                    s = spot(lv, xm, c, 0.35, 0.83, (x0, x1, y0, y1))
                    if s:
                        place("cafe table, 2 seats", "Interior | %s cafe table" % tag, s[0], s[1], z)
        for cx, cy in pts:
            s = spot(lv, cx, cy, 0.89, 0.89, (x0, x1, y0, y1))
            if s:
                place("round table, 4 seats", "Interior | %s round table" % tag, s[0], s[1], z)
    elif kind == "alcove":                       # L1 notch alcove (bsa_n292, plan B, research 3777ce19): teal
        # end wall with the banquette set (north alcove: north wall; the south alcove is its mirror), a lounge
        # group of four chairs in the other half, a blue carpet inset in the corridor's grey concrete floor and
        # a linear pendant over the banquette table; west of XV the teal face stops under the L2 corridor
        zt = zc if zc not in (None, False) else ceil_of(lv)
        south = (y0 + y1) / 2 < 0
        ya = y0 + 0.012 if south else y1 - 0.012
        pa = part("Interior | notch alcove accent walls")
        for xa, xb, zb in ((x0 + 0.02, XV, LV[lv + 1] - SLAB), (XV, x1 - 0.02, zt)):
            pa.face([(xa, ya, z), (xb, ya, z), (xb, ya, zb), (xa, ya, zb)], MAT["teal"])
        cy0, cy1 = (y0 + 0.04, y1 - 0.30) if south else (y0 + 0.30, y1 - 0.04)
        zk = z + 0.008
        part("Interior | notch alcove inset carpet").face(
            [(XV - 0.10, cy0, zk), (x1 - 0.04, cy0, zk), (x1 - 0.04, cy1, zk), (XV - 0.10, cy1, zk)],
            MAT["carpet_alc"], normal=(0, 0, 1))
        xm = (x0 + x1) / 2
        yb = y0 + 0.83 if south else y1 - 0.83
        s = spot(lv, xm, yb, 0.74, 0.80, (x0, x1, y0, y1), gap=0.0)
        if s:
            place("banquette set", "Interior | %s banquette set" % tag, s[0], s[1], z, math.pi if south else 0.0)
        s = spot(lv, xm, -11.55 if south else 10.25, 0.89, 0.89, (x0, x1, y0, y1), gap=0.0)
        if s:
            place("lounge group, 4 chairs", "Interior | %s lounge group" % tag, s[0], s[1], z)
        # bsa_n292: rectangular duct with seamed sections and a high return grille.
        duct = part("Interior | alcove ceiling services")
        dx = XV + .46
        box(duct, MAT["duct_int"], dx-.23, y0+.02, zt-.48, dx+.23, y1-.02, zt-.11)
        for i in range(5):
            yy = y0 + (i+.5)*(y1-y0)/5
            box(duct, MAT["steel"], dx-.245, yy-.015, zt-.50, dx+.245, yy+.015, zt)
        gy = ya + (.021 if south else -.021)
        box(duct, MAT["dark"], dx+.35, gy-.014, zt-.84, dx+1.02, gy+.014, zt-.50)
        for i in range(8):
            zz = zt-.82+i*.04
            box(duct, MAT["duct_int"], dx+.36, gy-.019, zz, dx+1.01, gy+.019, zz+.012)
        pp = part("Interior | notch alcove pendants")
        yp, zp = yb + (0.07 if south else -0.07), z + 3.30     # over the banquette table (bsa_n292)
        box(pp, MAT["dark"], xm - 0.60, yp - 0.04, zp + 0.01, xm + 0.60, yp + 0.04, zp + 0.07, skip=("-z",))
        box(pp, MAT["led"], xm - 0.60, yp - 0.04, zp, xm + 0.60, yp + 0.04, zp + 0.01, skip=("+z",))
        for xr in (xm - 0.45, xm + 0.45):
            cyl(pp, MAT["dark"], (xr, yp, zp + 0.07), (xr, yp, zt), 0.006, seg=4, caps=False, smooth=False)
    elif kind == "collab":                       # collaboration area: tables for four on a loose grid
        for cx in axis_positions(x0, x1, 1.03, 2.4, 0.3):
            for cy in axis_positions(y0, y1, 1.03, 2.4, 0.3):
                s = spot(lv, cx, cy, 1.03, 1.03, (x0, x1, y0, y1))
                if s:
                    place("commons table", "Interior | %s commons table" % tag, s[0], s[1], z)
    elif kind == "loading":
        place("storage rack", "Interior | %s storage rack" % tag, x0 + 0.36, y0 + 1.5, z, math.pi / 2)
        place("storage rack", "Interior | %s storage rack" % tag, x0 + 2.9, y0 + 0.36, z)
    elif kind == "lounge":
        for cx in axis_positions(x0, x1, 1.0, 3.4):
            for cy in axis_positions(y0, y1, 1.6, 4.4, 0.3):
                s = spot(lv, cx, cy, 1.0, 1.6, (x0, x1, y0, y1))
                if not s:
                    continue
                place("sofa, orange", "Interior | %s sofa" % tag, s[0], s[1] - 1.15, z, math.pi)
                place("sofa, blue", "Interior | %s sofa" % tag, s[0], s[1] + 1.15, z, 0.0)
                place("low table", "Interior | %s low table" % tag, s[0], s[1], z)
    elif kind == "conf":                         # largest table that fits, along the room's long axis
        dx, dy = x1 - x0, y1 - y0
        lo, hi = min(dx, dy), max(dx, dy)
        rot = 0.0 if dx >= dy else math.pi / 2
        for pr, hx, hy, ok in (("conference table, 14 seats", 3.19, 1.21, lo > 5.6),
                               ("conference table, 8 seats", 1.5, 1.06, hi >= 4.4 and lo >= 2.6),
                               ("conference table, 6 seats", 1.15, 1.01, hi >= 3.2 and lo >= 2.5),
                               ("round table, 4 seats", 0.89, 0.89, True)):
            if ok:
                s = spot(lv, (x0 + x1) / 2, (y0 + y1) / 2, hy if rot else hx, hx if rot else hy, (x0, x1, y0, y1))
                if s:
                    place(pr, "Interior | %s conference table" % tag, s[0], s[1], z, rot)
                    break
        place("display screen", "Interior | %s display screen" % tag, (x0 + x1) / 2, y1 - 0.045, z + 1.0, math.pi)
    elif kind == "meet":
        s = spot(lv, (x0 + x1) / 2, (y0 + y1) / 2, 1.03, 1.03, (x0, x1, y0, y1)) or ((x0 + x1) / 2, (y0 + y1) / 2)
        place("commons table", "Interior | %s meeting table" % tag, s[0], s[1], z)
    elif kind == "study":
        if lv == 4:
            nb, ns = "Interior | fifth-floor nuclear engineering study bench", "Interior | fifth-floor study seat"
        else:
            nb, ns = "Interior | %s study bench" % tag, "Interior | %s study seat" % tag
        if x1 - x0 >= 4.2:
            for cx in axis_positions(x0, x1, 1.5, 3.6):
                for cy in axis_positions(y0, y1, 0.9, 3.0):
                    place("study bench", nb, cx, cy, z)
                    for dx in (-1.05, -0.35, 0.35, 1.05):
                        place("study seat", ns, cx + dx, cy - 0.55, z)
        else:                                   # notch alcove: one bench along the slot glazing
            xw = x1 if ext == "e" else x0
            sg = -1.0 if ext == "e" else 1.0
            rb = -math.pi / 2 if ext == "e" else math.pi / 2
            for cy in axis_positions(y0, y1, 1.5, 3.6, 0.3):
                place("study bench", nb, xw + sg * 0.40, cy, z, rb)
                for dy in (-1.05, -0.35, 0.35, 1.05):
                    place("study seat", ns, xw + sg * 0.95, cy + dy, z)


def walls_x(p, ys, xa, xb, z0, z1, **kw):
    """E-W partitions at each y; xa/xb None = inner face of the exterior wall"""
    for y in ys:
        pwall(p, "x", y, W(y) if xa is None else xa, Ex(y) if xb is None else xb, z0, z1, **kw)


# west pier shafts: hatched X-boxes inside the three west brick piers on plans B-F (x wall..-2.5)
SHAFTS_W = [(14.3, 19.5), (-9.65, -4.2), (-33.55, -27.6)]
SHAFT_X1 = -2.5
CORES = {}           # level index -> [(x0, x1, y0, y1)] service cores (plans D-F); furniture keeps clear
DOORS = []           # (axis, c, d0, d1, z0) door openings recorded by pwall


def clear(lv, cx, cy, hx, hy, gap=0.3):
    for x0, x1, y0, y1 in CORES.get(lv, ()):
        if cx + hx + gap > x0 and cx - hx - gap < x1 and cy + hy + gap > y0 and cy - hy - gap < y1:
            return False
    return True


def door_near(xf, y, z, h=0.95):
    """True when a door in a N-S wall at x ~ xf overlaps y +- h on the level at z"""
    return any(ax == "y" and abs(c - xf) < 0.2 and abs(dz - z) < 0.5 and d0 < y + h and d1 > y - h
               for ax, c, d0, d1, dz in DOORS)


TAKEN = {}           # level index -> footprints (x0, x1, y0, y1) of furniture placed through spot()
NUDGE = sorted({(s * d, 0.0) for d in (0.15, 0.3, 0.45, 0.6, 0.9) for s in (-1, 1)}
               | {(0.0, s * d) for d in (0.15, 0.3, 0.45, 0.6, 0.9) for s in (-1, 1)}
               | {(sx * d, sy * d) for d in (0.3, 0.6) for sx in (-1, 1) for sy in (-1, 1)},
               key=lambda v: (abs(v[0]) + abs(v[1]), v))


def door_free(z, r, d=0.85, tol=0.02):
    """True when footprint r = (x0, x1, y0, y1) keeps out of the clear zone (d deep, both sides) of
    every door recorded on the level at z"""
    for ax, c, d0, d1, dz in DOORS:
        if abs(dz - z) > 0.5:
            continue
        q = (d0, d1, c - d, c + d) if ax == "x" else (c - d, c + d, d0, d1)
        ox, oy = min(r[1], q[1]) - max(r[0], q[0]), min(r[3], q[3]) - max(r[2], q[2])
        if ox > 0 and oy > 0 and ox * oy > tol:
            return False
    return True


def spot(lv, cx, cy, hx, hy, room, gap=0.3):
    """(cx, cy) or the nearest nudge (up to 0.9 m) where a footprint of half size hx, hy stays inside
    the room faces room = (x0, x1, y0, y1), clear of service cores, door clear zones and furniture
    already placed through spot(); None when there is no such position"""
    for ddx, ddy in [(0.0, 0.0)] + NUDGE:
        x, y = cx + ddx, cy + ddy
        r = (x - hx, x + hx, y - hy, y + hy)
        if r[0] < room[0] + 0.02 or r[1] > room[1] - 0.02 or r[2] < room[2] + 0.02 or r[3] > room[3] - 0.02:
            continue
        if not clear(lv, x, y, hx, hy, gap) or not door_free(LV[lv], r):
            continue
        if any(min(r[1], t[1]) - max(r[0], t[0]) > -0.05 and min(r[3], t[3]) - max(r[2], t[2]) > -0.05
               for t in TAKEN.get(lv, ())):
            continue
        TAKEN.setdefault(lv, []).append(r)
        return x, y
    return None


def core_box(p, x0, x1, y0, y1, z0, z1, door="e", t=0.15):
    """hollow grey service core (restrooms / shafts): four walls, a lid under the ceiling and a closed
    door leaf on the door face, so section cuts read as an enclosed room rather than a solid block"""
    C = MAT["core"]
    box(p, C, x0, y0, z0, x0 + t, y1, z1)
    box(p, C, x1 - t, y0, z0, x1, y1, z1)
    box(p, C, x0 + t, y0, z0, x1 - t, y0 + t, z1)
    box(p, C, x0 + t, y1 - t, z0, x1 - t, y1, z1)
    box(p, C, x0 + t, y0 + t, z1 - 0.05, x1 - t, y1 - t, z1)
    if door is None:
        return
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    d = part("Interior | service core doors")
    if door == "e":
        box(d, MAT["wood"], x1, ym - 0.5, z0, x1 + 0.04, ym + 0.5, z0 + 2.15)
    elif door == "n":
        box(d, MAT["wood"], xm - 0.5, y1, z0, xm + 0.5, y1 + 0.04, z0 + 2.15)
    else:
        box(d, MAT["wood"], xm - 0.5, y0 - 0.04, z0, xm + 0.5, y0, z0 + 2.15)


def cores(lv, rects):
    """grey service cores at the plan positions, floor to ceiling, door leaf on the corridor (east) face"""
    CORES[lv] = list(rects)
    p = part("Interior | L%d service cores (estimate)" % (lv + 1))
    for x0, x1, y0, y1 in rects:
        core_box(p, x0, x1, y0, y1, LV[lv], ceil_of(lv))
        ROOMS.append((lv + 1, "service core", x0, x1, y0, y1))


def xr_in(a, b):
    """usable x range of IN over the y band a..b (notches included, west pier shafts excluded)"""
    ys = [a + 0.08 + (b - a - 0.16) * k / 40 for k in range(41)]
    x0, x1 = max(W(y) for y in ys), min(Ex(y) for y in ys)
    for s0, s1 in SHAFTS_W:
        if min(b, s1) - max(a, s0) > 0.3:
            x0 = max(x0, SHAFT_X1 + 0.07)
    return x0, x1


# east-band and west-zone room breaks bracket the notch returns (E: -15.2/-9.7, 8.7/14.15;
# W: -15.3/-9.7, 8.6/14.15); every other break lands on a pier between punched windows
def east_band(lv, breaks, kinds, dmap=None, zcs=None):
    """kinds "alcove" = L1 notch alcove open to the corridor (no wall, no door; a painted header under
    the L2 wall at XV); "void" = open to below (no furniture; the corridor steps east to a solid wall
    at XV: plan C, research 3777ce19); zcs = {room index: fixture height} for rooms that rise through
    the floor above"""
    z0, z1 = LV[lv], ceil_of(lv)
    pw = part("Interior | L%d partitions" % (lv + 1))
    walls_x(pw, breaks[1:-1], 16.6, None, z0, z1)
    rooms = list(zip(breaks[:-1], breaks[1:]))
    OPEN = ("void", "alcove")
    doors = []                            # dmap = {room index: doors} overrides the default north-end door
    for i, (a, b) in enumerate(rooms):
        if kinds[i] not in OPEN:
            doors += (dmap or {}).get(i, doors_for([a, b]))
    s = breaks[0]
    for i, (a, b) in enumerate(rooms):
        if kinds[i] not in OPEN:
            continue
        if a > s:                         # the corridor wall runs into the break wall's face
            pwall(pw, "y", 16.54, s, a + 0.07, z0, z1, t=0.12, doors=[d for d in doors if s <= d[0] < a])
        if kinds[i] == "void":
            pwall(pw, "y", XV - 0.06, a + 0.07, b - 0.07, z0, z1, t=0.12)
            ROOMS.append((lv + 1, "open to below (double-height notch alcove)", XV, round(xr_in(a, b)[1], 2),
                          round(a, 2), round(b, 2)))
        else:
            box(pw, MAT["wall"], XV - 0.12, a + 0.07, 3.40, XV, b - 0.07, LV[lv + 1] - SLAB)
        s = b - 0.07
    pwall(pw, "y", 16.54, s, breaks[-1], z0, z1, t=0.12, doors=[d for d in doors if s <= d[0]])
    for i, ((a, b), k) in enumerate(zip(rooms, kinds)):   # the last room ends on the stair wall
        if k == "void":
            continue
        fill(k, 16.60, xr_in(a, b)[1], a + (0.0 if a == breaks[0] else 0.07),
             b - (0.12 if b == breaks[-1] else 0.07), lv, side="x0", ext="e", zc=(zcs or {}).get(i))


def west_zone(lv, breaks, kinds, xe=9.9, dmap=None, sides=None, open_at=()):
    """west rooms between the exterior wall and a corridor-side wall at xe (one value or one per room);
    dmap = {room index: doors} overrides the default door near each room's north end; sides =
    {room index: side} overrides the teaching / hood wall (default "x1", the corridor-side wall);
    open_at = break indices (into breaks[1:-1]) where one room continues and only the corridor-wall
    jog is built (the two segments are furnished separately and recorded as one room)"""
    z0, z1 = LV[lv], ceil_of(lv)
    pw = part("Interior | L%d partitions" % (lv + 1))
    xes = list(xe) if isinstance(xe, (list, tuple)) else [xe] * len(kinds)
    for i, y in enumerate(breaks[1:-1]):
        if i in open_at:
            if abs(xes[i] - xes[i + 1]) > 0.01:
                pwall(pw, "x", y, min(xes[i], xes[i + 1]) - 0.07, max(xes[i], xes[i + 1]) + 0.07, z0, z1)
            continue
        pwall(pw, "x", y, W(y), max(xes[i], xes[i + 1]), z0, z1)
    for i, ((a, b), x_) in enumerate(zip(zip(breaks[:-1], breaks[1:]), xes)):
        pwall(pw, "y", x_, a, b, z0, z1, doors=(dmap or {}).get(i, doors_for([a, b])))
    for i, ((a, b), k, x_) in enumerate(zip(zip(breaks[:-1], breaks[1:]), kinds, xes)):
        fill(k, xr_in(a, b)[0], x_ - 0.07, a + (0.0 if a == breaks[0] or i - 1 in open_at else 0.07),
             b - (0.0 if b == breaks[-1] or i in open_at else 0.07), lv, side=(sides or {}).get(i, "x1"), ext="w")
        if i - 1 in open_at:                 # one room across an open break: merge the layout record
            r1, r0 = ROOMS.pop(), ROOMS.pop()
            ROOMS.append((r0[0], r0[1], min(r0[2], r1[2]), max(r0[3], r1[3]), r0[4], r1[5]))


# ---------------------------------------------------------------- L1-L2: high bay and north commons
HB_COLS_Y = [-27.0, -21.0, -15.6, -9.4, -3.2, 3.0, 8.6, 14.2, 20.0, 25.6]
YS_S, YS_N = -33.6, 32.40       # inner faces of the south party wall / north wall (+ tuck)


def build_high_bay():
    pc = part("High-bay | crane columns")
    for y in HB_COLS_Y:
        box(pc, MAT["steel"], -2.175, y - 0.175, 0.0, -1.825, y + 0.175, 7.3)
        box(pc, MAT["steel"], 10.425, y - 0.175, 0.0, 10.775, y + 0.175, 8.05)
    pp = part("Structure | west perimeter columns")
    for y in (26.171, 2.186, -22.4625):
        box(pp, MAT["steel"], -3.55, y - 0.2, 0.0, -3.15, y + 0.2, ROOF - SLAB)
    pr = part("High-bay | overhead crane runway beam")
    for x in (-2.0, 10.6):
        box(pr, MAT["yellow"], x - 0.17, -27.3, 6.85, x + 0.17, 25.9, 7.3)
    pb = part("High-bay | yellow overhead bridge crane")
    yb = 2.0
    box(pb, MAT["yellow"], -1.85, yb - 0.30, 7.35, 10.45, yb + 0.30, 7.70)   # r03: girder top below the beams
    box(pb, MAT["yellow"], -2.30, yb - 1.10, 7.30, -1.70, yb + 1.10, 7.72)
    box(pb, MAT["yellow"], 10.30, yb - 1.10, 7.30, 10.80, yb + 1.10, 7.72)
    box(pb, MAT["dark"], 1.0, yb + 0.30, 7.40, 1.6, yb + 0.55, 7.68)
    pt = part("High-bay | hanging crane trolley")
    box(pt, MAT["yellow"], 3.4, yb - 0.45, 6.75, 4.4, yb + 0.45, 7.35)
    box(pt, MAT["dark"], 3.55, yb - 0.25, 6.55, 4.25, yb + 0.25, 6.75)
    for dx in (-0.06, 0.06):
        bar(pt, MAT["dark"], (3.9 + dx, yb, 6.55), (3.9 + dx, yb, 4.62), 0.025)
    box(pt, MAT["yellow"], 3.72, yb - 0.12, 4.25, 4.08, yb + 0.12, 4.62)
    box(pt, MAT["dark"], 3.86, yb - 0.03, 3.98, 3.94, yb + 0.03, 4.25)
    # Plan C and ennead_int0028 show the void extending to the office wall.
    # Machine locations are estimates. Leave the crane drop zone and east aisle clear.
    for i, y in enumerate((-15.5, -4.5, 0.0, 11.5, 16.0, 21.5)):
        place("engine lathe", "Build@Scale | spindle row %02d" % i, 0.6, y, 0, math.pi / 2)
        if y != 0:
            place("knee mill", "Build@Scale | milling row %02d" % i, 4.0, y, 0)
    for k, (x, y, pr_, rot) in enumerate(((1.0, -24.4, "engine lathe", math.pi / 2),
                                          (1.0, -20.6, "engine lathe", math.pi / 2),
                                          (4.2, -24.2, "knee mill", 0.0), (4.2, -21.2, "knee mill", 0.0))):
        place(pr_, "Build@Scale | machine shop %s %02d" % (pr_, k + 1), x, y, 0.0, rot)
    for k, y in enumerate((-9.0, 7.0)):
        place("timber wall frame stack", "Build@Scale | timber wall frames %02d" % (k + 1), 3.6, y, 0.0)
    for k, y in enumerate((-24.0, -14.0, -2.0, 10.0, 20.0)):
        place("workbench", "Build@Scale | workbench %02d" % (k + 1), 7.0, y, 0.0, math.pi / 2)
    for k, x in enumerate((2.3, 4.9)):
        place("storage rack", "Build@Scale | storage rack %02d" % (k + 1), x, -26.75, 0.0)
    # L1 cores (research 2042dca8): north x 10.94-13.95, y 5.45-8.95 less a NW recess (x 10.94-12.35,
    # y 8.15-8.95), door on the east face y 7.50-8.55; south x 10.85-13.95, y -9.65..-6.45, door
    # y -7.85..-6.65, with a closet / shaft y -10.55..-9.65
    pc2 = part("Interior | L1 service cores (estimate)")
    for x0, x1, y0, y1 in ((12.35, 13.95, 5.45, 8.95), (10.94, 12.35, 5.45, 8.15),
                           (10.85, 13.95, -9.65, -6.45), (10.85, 13.95, -10.55, -9.65)):
        core_box(pc2, x0, x1, y0, y1, 0.0, LV[1] - SLAB, door=None)
    pd2 = part("Interior | service core doors")
    for y0, y1 in ((7.50, 8.55), (-7.85, -6.65)):
        box(pd2, MAT["wood"], 13.95, y0, 0.0, 13.99, y1, 2.15)
    CORES[0] = [(10.94, 13.95, 5.45, 8.95), (10.85, 13.95, -10.55, -6.45)]
    ROOMS.append((1, "service core", 10.94, 13.95, 5.45, 8.95))
    ROOMS.append((1, "service core", 10.85, 13.95, -10.55, -6.45))
    # r03 (review r02): exposed roof beams on the column lines, a silver spiral duct and pipes along the east
    # side above the benches, round high-bay pendants instead of linear rows (beam depth / duct size estimated;
    # beams stay above the crane end trucks, z 7.72)
    zc_ = LV[2] - SLAB
    pbm = part("High-bay | exposed roof beams")
    for y in HB_COLS_Y:
        box(pbm, MAT["steel"], -3.10, y - 0.09, zc_ - 0.30, 10.42, y + 0.09, zc_ - 0.28)
        box(pbm, MAT["steel"], -3.10, y - 0.006, zc_ - 0.28, 10.42, y + 0.006, zc_ - 0.02)
        box(pbm, MAT["steel"], -3.10, y - 0.09, zc_ - 0.02, 10.42, y + 0.09, zc_)
    # Ennead int0028 and Purdue dedication photo show the ribbed, exposed
    # metal deck and close parallel secondary members. Spacing is estimated.
    deck = part("High-bay | exposed deck ribs")
    for i in range(89):
        y = -27.2 + i * .60
        box(deck, MAT["steel"], -3.08, y-.022, zc_-.075, 10.40, y+.022, zc_-.01)
    for x in (-2.8, 0.0, 2.8, 5.6, 8.4, 10.1):
        box(deck, MAT["steel"], x-.035, -27.2, zc_-.16, x+.035, 25.8, zc_-.075)
    pdu = part("High-bay | spiral duct and pipes")
    # duct along the east edge and below the crane bridge (7.30), carried on brackets off
    # the east columns so nothing hangs into the crane's travel path
    cyl(pdu, MAT["duct_int"], (9.70, -27.3, 6.85), (9.70, 25.9, 6.85), 0.30, seg=20)
    for y in HB_COLS_Y:
        box(pdu, MAT["steel"], 8.70, y - 0.04, 6.47, 10.425, y + 0.04, 6.55)
        cyl(pdu, MAT["duct_int"], (9.70, y - 0.03, 6.85), (9.70, y + 0.03, 6.85), 0.32, seg=20)
    for zz, rr, mat in ((6.66, 0.05, MAT["steel"]), (6.80, 0.04, MAT["rail_white"])):
        cyl(pdu, mat, (10.20, -27.3, zz), (10.20, 25.9, zz), rr, seg=8)
    # Parallel overhead services on cantilever supports, below bridge travel.
    for x, r in ((8.86, .115), (9.16, .082)):
        cyl(pdu, MAT["duct_int"], (x, -27.3, 6.75), (x, 25.9, 6.75), r, seg=16)
        for y in HB_COLS_Y:
            cyl(pdu, MAT["steel"], (x, y-.025, 6.75), (x, y+.025, 6.75), r+.015, seg=16)
            bar(pdu, MAT["steel"], (x, y, 6.55), (x, y, 6.75-r-.015), .028)
    plt = part("High-bay | round high-bay pendants")
    for i in range(len(HB_COLS_Y) - 1):
        yc = (HB_COLS_Y[i] + HB_COLS_Y[i + 1]) / 2
        if 0.4 < yc < 3.6:          # clear of the parked bridge crane
            continue
        for xc in (0.6, 4.3, 7.9):
            cyl(plt, MAT["dark"], (xc, yc, zc_ - 0.06), (xc, yc, zc_), 0.012, seg=6)
            cyl(plt, MAT["machine"], (xc, yc, zc_ - 0.24), (xc, yc, zc_ - 0.06), 0.24, seg=20)
            cyl(plt, MAT["led_hb"], (xc, yc, zc_ - 0.255), (xc, yc, zc_ - 0.24), 0.22, seg=20)
    fixtures(part("Interior | L1 light fixtures"), 10.9, 13.6, -27.2, 26.0, LV[1] - SLAB, dx=2.6, dy=3.0)
    ROOMS.append((1, "high bay (Build@Scale)", -3.7, 10.6, -27.6, round(YG - 0.08, 2)))
    # partitions
    north_partition()
    p = part("Interior | high-bay south partition")
    gpart(p, p, "x", -27.6, W(-27.6), 13.8, 0.0, LV[1] - SLAB, step=1.6, base=0.9, doors=[(-1.0, 0.8), (7.6, 8.6)])
    gpart(p, p, "x", -27.6, W(-27.6), 10.6, LV[1], LV[2] - SLAB, step=1.6, base=0.0)
    p = part("Interior | high-bay east partition")
    for a0, a1, dd in ((-27.6, -10.55, [(-16.4, -15.5), (-12.0, -10.8)]), (-6.45, 5.45, []),
                       (8.95, YG, [(12.0, 13.2), (20.0, 20.9), (21.6, 22.5)])):   # broken by the cores
        gpart(p, p, "y", 13.8, a0, a1, 0.0, LV[1] - SLAB, step=1.6, base=0.9, doors=dd)


# ---------------------------------------------------------------- north lobby (research 5aaf6ba9 + 69caba9e,
# plan B/C grid, ennead_int0028 = bsa_n290). Glass line y 26.45: west pier return x -3.83..-3.15, eight equal
# lites to the east jamb (x 8.07..8.22), white knee wall with a projecting sill (top 0.60), white transom bar
# z 4.07..4.17, black mullions, no door. East of the jamb the L1 lobby runs open under the L2 maple box: fluted
# maple slat wall on y 26.65 (x 8.22..11.50, dark reveals z 1.02 / 2.38), recessed slatted maple soffit z 3.25
# (x 8.22..11.35, y 26.65..31.85), smooth maple fascia z 3.15..4.85 with two dark HVAC slots, storefront glazing
# above it (build_l2). A 1.10 m passage (y 26.65..27.75) runs east to the corridor behind a white rail (y 27.73,
# x 3.95..10.75, six bays); three slatted platform benches sit end to end in front of the rail. Not modelled:
# the passage floor's 0.08-0.12 m fall and the 2-3 risers at x 10.75..11.35 (no geometry below z 0).
YG, XG0, XJ0, XJ1 = 26.45, -3.15, 8.07, 8.22


def north_partition():
    p = part("Interior | high-bay north partition")
    F, WH, zt = MAT["frame"], MAT["rail_white"], LV[2] - SLAB
    box(p, MAT["wall"], min(W(YG), XG0 - 0.3), YG - 0.08, 0.0, XG0, YG + 0.08, zt)   # west pier return
    box(p, MAT["wall"], XG0, YG - 0.075, 0.0, XJ0, YG + 0.075, 0.55)         # knee wall
    box(p, WH, XG0, YG - 0.11, 0.55, XJ0, YG + 0.11, 0.60)                   # projecting sill cap
    p.face([(XG0, YG, 0.60), (XJ0, YG, 0.60), (XJ0, YG, zt), (XG0, YG, zt)], MAT["glass_int"])
    box(p, F, XG0, YG - 0.03, 0.60, XJ0, YG + 0.03, 0.63)                    # bottom glazing channel
    box(p, F, XG0, YG - 0.05, zt - 0.06, XJ0, YG + 0.05, zt)                 # head
    box(p, WH, XG0, YG - 0.07, 4.07, XJ0, YG + 0.07, 4.17)                   # white transom bar
    for k in range(1, 8):                                                    # eight equal lites
        x = XG0 + (XJ0 - XG0) * k / 8
        box(p, F, x - 0.03, YG - 0.06, 0.63, x + 0.03, YG + 0.06, zt - 0.06)


def lobby_north(pw, z1):
    MP, WL, DK = MAT["maple"], MAT["wall"], MAT["dark"]
    zs = 3.25                                                                # soffit (slat underside)
    pj = part("Interior | north lobby maple jamb and box fascia")
    box(pj, MP, XJ0, YG - 0.08, 0.0, XJ1, 26.69, 3.15)                       # smooth maple jamb strip
    box(pj, MP, XJ0, YG - 0.08, 3.15, XJ1, YS_N, 4.85)                       # spandrel fascia (hides the L2 slab)
    box(pj, MP, XJ0, 31.85, 0.0, XJ1, YS_N, 3.15)                            # north pier (plan B)
    for y0, y1 in ((26.95, 29.05), (29.55, 31.65)):                          # two dark linear HVAC slots
        box(pj, DK, XJ0 - 0.012, y0, 3.42, XJ0 + 0.01, y1, 3.55)
    ps = part("Interior | north lobby fluted maple slat wall")
    box(ps, WL, XJ1, 26.39, 0.0, 11.50, 26.58, z1)                           # wall (white to the high bay)
    box(ps, MAT["wood"], XJ1, 26.58, 0.0, 11.50, 26.61, zs + 0.05)           # darker wood in the flutes
    for za, zb in ((0.995, 1.045), (2.355, 2.405)):                          # dark horizontal reveals
        box(ps, DK, XJ1, 26.61, za, 11.50, 26.62, zb)
    for i in range(int((11.50 - XJ1) / 0.075)):
        x = XJ1 + 0.009 + i * 0.075
        for za, zb in ((0.0, 0.995), (1.045, 2.355), (2.405, zs)):
            box(ps, MP, x, 26.61, za, x + 0.058, 26.65, zb)
    box(pw, WL, 11.50, YG, 0.0, 13.87, 26.65, z1)                            # plain wall on to the corridor
    pf = part("Interior | north lobby slatted maple soffit")
    pf.face([(XJ1, 26.61, zs + 0.06), (11.47, 26.61, zs + 0.06), (11.47, 31.85, zs + 0.06),
             (XJ1, 31.85, zs + 0.06)], DK, normal=(0, 0, -1))
    x = XJ1 + 0.02
    while x + 0.05 <= 11.35:
        box(pf, MP, x, 26.61, zs, x + 0.05, 31.85, zs + 0.04, skip=("+z",))
        x += 0.09
    for yy in (27.95, 29.6, 31.05):                                          # small square downlights
        box(pf, MAT["led"], 9.69, yy - 0.09, zs - 0.012, 9.87, yy + 0.09, zs + 0.04, skip=("+z",))
    box(pw, WL, 11.35, 26.61, 3.15, 11.47, 31.85, z1)                        # bulkhead over the risers
    box(pw, WL, XJ1, 31.85, 0.0, 11.47, 31.97, z1)                           # north wall under the box
    box(pw, WL, 10.75, 27.675, 0.0, 11.35, 27.825, zs)                       # passage wall (plan B)
    box(pw, WL, 11.35, 27.675, 0.0, 13.85, 27.825, z1)
    pr = part("Interior | north lobby passage guard rail")
    R, yr, xa, xb = MAT["rail_white"], 27.73, 3.95, 10.75
    for za, zb in ((0.86, 0.90), (0.75, 0.78)):
        box(pr, R, xa, yr - 0.02, za, xb, yr + 0.02, zb)
    for k in range(7):
        x = min(xa + (xb - xa) * k / 6, xb - 0.02)
        box(pr, R, x - 0.02, yr - 0.02, 0.0, x + 0.02, yr + 0.02, 0.86)
    for k in range(3):                                                       # butted end to end (bsa_n290)
        place("lobby bench", "Interior | lobby slatted bench %02d" % (k + 1), 4.05 + 1.93 * (k + 0.5), 28.055, 0.0)
    ROOMS.append((1, "north lobby (double height, L1-L2)", round(W(28.0), 2), XJ0, 27.75, YS_N))
    ROOMS.append((1, "lobby under the L2 maple box (open, slatted soffit z 3.25)", XJ1, 11.35, 27.75, 31.85))
    ROOMS.append((1, "passage to the east corridor (behind the lobby rail)", 3.95, 13.85, 26.65, 27.75))


def build_l1_commons():
    pw = part("Interior | L1 partitions")
    z1 = LV[1] - SLAB
    lobby_north(pw, z1)
    fill("lounge", W(28.0), 2.7, 26.62, YS_N - 0.05, 0, zc=False)
    fixtures(part("Interior | L1 light fixtures"), W(28.0) + 0.3, 7.5, 26.6, 32.1, LV[2] - SLAB, dx=2.6, dy=2.9)
    fixtures(part("Interior | L1 light fixtures"), 11.6, 16.4, 26.8, 32.2, z1, dx=2.4, dy=2.8)
    # plan B: east strip between the crane columns and the glass corridor wall - conference room and
    # office to the north, an office to the south (doors on the corridor, x 13.8), small rooms against
    # the two cores (desk on the core)
    pwall(pw, "y", 10.94, 13.64, YG, 0.0, z1)
    walls_x(pw, [13.64, 21.2, YG], 10.94, 13.87, 0.0, z1)
    fill("conf", 11.01, 13.73, 21.27, YG - 0.07, 0, zc=False)
    fill("office", 11.01, 13.73, 13.71, 21.13, 0, zc=False)
    pwall(pw, "y", 10.94, -21.7, -15.0, 0.0, z1)
    walls_x(pw, [-21.7, -15.0], 10.94, 13.87, 0.0, z1)
    fill("office", 11.01, 13.73, -21.63, -15.07, 0, zc=False)
    pwall(pw, "x", 3.05, 10.94, 13.87, 0.0, z1, doors=[(11.6, 12.5)])
    pwall(pw, "y", 10.94, 3.05, 5.45, 0.0, z1)
    fill("office", 11.01, 13.73, 3.12, 5.38, 0, zc=False)
    pwall(pw, "x", -4.05, 10.94, 13.87, 0.0, z1, doors=[(11.6, 12.5)])
    pwall(pw, "y", 10.94, -6.45, -4.05, 0.0, z1)
    fill("office", 11.01, 13.73, -6.38, -4.12, 0, side="y0", zc=False)
    # plan B benching: four-seat clusters below the east duct (x 8.2..10.4, clear of the crane columns)
    # and a block of four south of the south office
    pb = [(9.3, y) for y in (24.15, 21.7, 19.25, 16.8, 14.35, -16.3, -18.75)]
    pb += [(x, y) for x in (9.5, 12.1) for y in (-23.0, -25.45)]
    for k, (x, y) in enumerate(pb):
        place("bench desks, 4 seats", "Interior | L1 open office bench desks %02d" % (k + 1), x, y, 0.0)
    ROOMS.append((1, "open office benching (in the high bay)", 8.2, 13.73, -27.3, 26.1))
    # south: NANO-BIO LAB (x -3.4..7.06) and LASER ADDITIVE LAB (x 7.06..13.8) either side of a wall
    # on x 7.06 (research 2042dca8 room names; plan B walls)
    pwall(pw, "y", 7.06, YS_S, -27.6, 0.0, z1)
    pwall(pw, "y", 13.8, YS_S, -27.6, 0.0, z1, doors=[(-29.4, -28.4)])
    fill("lab", xr_in(YS_S, -27.6)[0], 6.99, YS_S, -27.65, 0, side="x1", ext="w")
    fill("lab", 7.13, 13.73, YS_S, -27.65, 0, side="x0")
    # east band (plan B): conference room, benching, team room, double-height notch alcoves open to the
    # corridor (teal end wall, banquette set, lounge group of four, inset carpet: bsa_n292, research 3777ce19),
    # two service shafts, the loading room behind the overhead door and service door, a store and three
    # conference rooms
    shafts = [(16.67, 18.6, -9.63, -8.6), (16.67, 18.3, 7.6, 8.63)]
    CORES[0] = CORES.get(0, []) + shafts
    ps = part("Interior | L1 service cores (estimate)")
    for a, b, c, d in shafts:
        core_box(ps, a, b, c, d, 0.0, z1)
        ROOMS.append((1, "service shaft", a, b, c, d))
    east_band(0, [YS_S, -27.55, -21.6, -15.2, -9.7, -6.9, 2.475, 5.7, 8.7, 14.15, 18.65, 21.85, 26.0],
              ["conf", "bench", "team", "alcove", "office", "loading", "store", "office", "alcove", "conf", "conf",
               "conf"], dmap={7: [(5.95, 6.95)]},
              zcs={3: ceil_of(1), 8: ceil_of(1)})



# ---------------------------------------------------------------- L2-L5
def centre_lounge(lv, cys, cx=12.37):
    """plan D lounge strip (x 10.74..14.0, open to the east corridor): sofa pairs facing across a low
    table alternate with round tables for four, a pendant pair over each group; groups that would
    touch a service core are skipped"""
    z = LV[lv]
    for k, cy in enumerate(cys):
        if not clear(lv, cx, cy, 1.52, 1.0):
            continue
        if k % 2:
            place("round table, 4 seats", "Interior | L%d lounge strip round table" % (lv + 1), cx, cy, z)
        else:
            place("sofa, orange", "Interior | L%d lounge strip sofa" % (lv + 1), cx - 1.1, cy, z, math.pi / 2)
            place("sofa, blue", "Interior | L%d lounge strip sofa" % (lv + 1), cx + 1.1, cy, z, -math.pi / 2)
            place("low table", "Interior | L%d lounge strip table" % (lv + 1), cx, cy, z, math.pi / 2)
        fixtures(part("Interior | L%d light fixtures" % (lv + 1)), cx - 1.3, cx + 0.9, cy - 0.9, cy + 0.9,
                 ceil_of(lv), dx=2.2, dy=1.8)
        ROOMS.append((lv + 1, "lounge strip seating", round(cx - 1.52, 2), round(cx + 1.52, 2),
                      round(cy - 1.0, 2), round(cy + 1.0, 2)))


def build_l2():
    """L2 (plan C): glass-fronted strip facing the high-bay void (offices, benching rooms, a conference
    room and a service core between solid dividers; corridor wall x 14.45), north meeting room and
    huddle room, a south collaboration room open to a cross corridor, two offices and a store"""
    lv, z0, z1 = 1, LV[1], ceil_of(1)
    pg = part("Interior | glass partitions")
    pfr = part("Interior | partition frames and bases")
    pw = part("Interior | L2 partitions")
    XC = 14.45
    ys = [-27.6, -24.56, -18.27, -15.06, -9.95, -6.86, -0.51, 5.66, 7.75, 11.02, 17.19, 23.54, 26.4]
    ks = ["office", "bench", "office", "conf", "office", "bench", "bench", "core", "office", "bench", "bench",
          "office"]
    gpart(pg, pfr, "y", 10.85, -27.6, 26.4, z0, z1, step=1.2)
    walls_x(pw, ys, 10.85, XC + 0.07, z0, z1)
    drs = [((a + b) / 2 - 0.5, (a + b) / 2 + 0.5) if k == "core" else (b - 1.25, b - 0.25)
           for (a, b), k in zip(zip(ys[:-1], ys[1:]), ks)]
    pwall(pw, "y", XC, -27.6, 26.4, z0, z1, doors=drs)    # doors first: fill() keeps furniture clear of them
    for (a, b), k in zip(zip(ys[:-1], ys[1:]), ks):
        if k == "core":
            cores(lv, [(10.92, XC - 0.07, a + 0.07, b - 0.07)])
        else:
            fill(k, 10.92, XC - 0.07, a + 0.07, b - 0.07, lv)
    # north maple box (plan C x 8.05..11.30, y 26.45..32.30; research 5aaf6ba9): the maple fascia below z 4.85
    # (lobby_north) hides the L2 slab, storefront glazing above it looks west over the lobby void, the south
    # face closes the high-bay side over the L1 slat wall; door on the east wall to the cross corridor
    yn = YS_N - 0.04
    box(pw, MAT["wall"], XJ0, 26.39, LV[1] - SLAB, 10.85, 26.51, z1)
    gpart(pg, pfr, "y", (XJ0 + XJ1) / 2, 26.51, yn, 4.85, z1, step=1.2, frame=MAT["frame"])
    pwall(pw, "y", 11.30, 26.51, yn, z0, z1, mat=MAT["maple"], doors=[(26.62, 27.52)])
    pwall(pw, "x", 32.40, 7.79, 8.47, z0, 7.4, t=0.12, mat=MAT["wood"])   # closure under the transfer beam
    for k, yy in enumerate((28.65, 30.95)):      # plan C: two tables in the box
        place("commons table", "Interior | L2 meeting room table %02d" % (k + 1), 9.75, yy, z0)
    place("display screen", "Interior | L2 meeting room display screen", 11.185, 29.55, z0 + 1.0, -math.pi / 2)
    carpet(part("Interior | carpet tile areas"), XJ1 + 0.03, 11.22, 26.55, yn, z0)
    fixtures(part("Interior | L2 light fixtures"), 8.5, 11.0, 26.8, yn - 0.2, z1, dx=1.9, dy=2.0)
    ROOMS.append((2, "meeting (maple box)", XJ1, 11.30, 26.51, round(yn, 2)))
    fill("huddle", 11.37, 16.48, 27.6, YS_N - 0.05, lv, pts=[(13.45, 31.25), (13.45, 29.0)])   # stair path kept
    # south (plan C): collaboration room open to a cross corridor (y -29.62..-27.6) that runs east to the
    # corridor; two offices and a store on the corridor
    pwall(pw, "x", -29.62, 7.93, XC + 0.07, z0, z1, doors=[(8.7, 9.7), (12.0, 13.0)])
    pwall(pw, "x", -32.0, 10.47, XC + 0.07, z0, z1)
    for x in (7.93, 10.47):
        pwall(pw, "y", x, YS_S, -29.55, z0, z1)
    pwall(pw, "y", XC, YS_S, -29.55, z0, z1, doors=[(-33.4, -32.5)])
    fill("collab", xr_in(YS_S, -27.6)[0], 7.86, YS_S, -27.67, lv, ext="w")
    fill("office", 8.0, 10.4, YS_S, -29.69, lv)
    fill("office", 10.54, XC - 0.07, -31.93, -29.69, lv, side="y0")
    fill("store", 10.54, XC - 0.07, YS_S, -32.07, lv)
    east_band(lv, [YS_S, -31.2, -24.8, -18.5, -15.2, -9.7, -6.6, -0.9, 5.6, 8.7, 14.15, 17.1, 23.3, 26.0],
              ["office", "bench", "bench", "office", "void", "office", "bench", "bench", "office", "void",
               "office", "bench", "office"])


def build_l3():
    """L3 (plan D): three west active-learning classrooms with operable partitions (corridor-side wall
    x 10.67), two notch classrooms reaching x 13.84 (the south one wraps a grey service core in its
    north-east corner), a lounge strip x 10.74..14.0 open to the east corridor (14.0..16.54), a second
    core in the strip, east classrooms and offices"""
    lv, z0, z1 = 2, LV[2], ceil_of(2)
    cores(lv, [(10.74, 13.84, 5.45, 8.53), (10.74, 13.84, -12.8, -9.77)])
    west_zone(lv, [YS_S, -15.3, -9.7, 8.6, 14.15, YS_N], ["class"] * 5, xe=[10.67, 13.84, 10.67, 13.84, 10.67],
              dmap={0: [(-27.0, -26.0), (-16.9, -15.9)], 1: [(-14.4, -13.4), (-11.79, -10.79)],
                    2: [(-5.0, -4.0), (0.4, 1.4)],
                    4: [(19.6, 20.6), (30.8, 31.8)]}, sides={1: "y0"})
    pt = part("Interior | L3 operable partition track and stack")
    for yt in (-21.05, -3.2, 26.171):        # each track meets the west wall on a mullion or on brick
        box(pt, MAT["dark"], W(yt) + 0.05, yt - 0.05, z1 - 0.10, 10.6, yt + 0.05, z1)
        box(pt, MAT["wood"], 9.82, yt - 0.30, z0, 10.6, yt + 0.30, z1 - 0.10)
    east_band(lv, [YS_S, -28.0, -21.6, -15.2, -9.7, 8.7, 14.15, 20.4, 23.15, 26.0],
              ["office", "meet", "office", "study", "class", "study", "conf", "meet", "meet"])
    centre_lounge(lv, [-30.0, -24.5, -19.0, -6.5, -1.0, 3.5, 17.5, 23.0, 28.5])
    ROOMS.append((3, "corridor", 14.0, 16.47, YS_S, YS_N))


def build_l4():
    """L4 (plan E): narrow east corridor (wall x 14.85); inner N-S corridor x 0.42..2.12 and a cross
    corridor y 27.73..29.29 that ends at one west lite; west office column, north office row and an
    open meeting area at the stair door; conference room, meeting room, benching and a lounge;
    two west teaching labs with butcher-block benches (ennead_dsc6339), an inner table-group classroom,
    a lab around the south core, a large classroom, a south-west classroom and a conference room to
    the south; two grey service cores"""
    lv, z0, z1 = 3, LV[3], ceil_of(3)
    pw = part("Interior | L4 partitions")
    XC, yn = 14.85, YS_N - 0.05
    cores(lv, [(11.0, 14.78, 4.6, 8.5), (11.0, 14.78, -10.5, -6.4)])
    pwall(pw, "y", XC, YS_S, 27.73, z0, z1,
          doors=[(-28.9, -27.9), (-26.3, -25.3), (-17.3, -16.3), (-8.95, -7.95), (-6.2, -5.2), (0.6, 1.6),
                 (3.0, 4.0), (6.05, 7.05), (9.2, 13.6), (25.9, 26.9)])
    pwall(pw, "x", 27.73, 2.12, XC, z0, z1, doors=[(12.6, 13.6)])
    pwall(pw, "x", 29.286, W(29.286), 11.35, z0, z1, doors=[(-0.6, 0.4), (3.6, 4.6), (6.9, 7.9), (9.9, 10.9)])
    xs = [0.773, 5.307, 8.33, 11.35]           # north mullions 0.773 / 5.307, jamb 8.33, brick 11.35
    for x in xs:
        pwall(pw, "y", x, 29.286, YS_N, z0, z1)
    wb = [2.186, 5.243, 8.6, 14.15, 17.2, 20.2, 23.057, 27.73]
    walls_x(pw, wb[1:], None, 0.42, z0, z1)
    pwall(pw, "y", 0.42, wb[0], wb[-1], z0, z1, doors=[(b - 1.5, b - 0.5) for b in wb[1:]])
    pwall(pw, "y", 2.12, 20.2, 27.73, z0, z1, doors=[(21.6, 22.6), (25.2, 26.2)])
    pwall(pw, "y", 5.9, 20.2, 27.73, z0, z1)
    pwall(pw, "x", 23.9, 2.12, 5.9, z0, z1)
    pwall(pw, "x", 20.2, 2.12, XC, z0, z1)
    pwall(pw, "y", 11.0, 16.6, 20.2, z0, z1, doors=[(17.4, 18.4)])
    pwall(pw, "x", 16.6, 11.0, XC, z0, z1)
    pwall(pw, "y", 11.0, 2.186, 4.6, z0, z1)
    pwall(pw, "x", 2.186, W(2.186), XC, z0, z1, doors=[(0.8, 1.8)])
    walls_x(pw, [-4.0, -15.3, -27.3], None, XC, z0, z1)
    pwall(pw, "y", 5.5, -4.0, 2.186, z0, z1)
    pwall(pw, "y", 7.2, -15.3, -4.0, z0, z1, doors=[(-5.6, -4.6)])
    pwall(pw, "y", 9.45, YS_S, -27.3, z0, z1, doors=[(-28.7, -27.7)])
    # north office row and the open meeting area in front of the stair door
    fill("office", xr_in(29.36, yn)[0], xs[0] - 0.07, 29.36, yn, lv, ext="w")
    for a, b in zip(xs[:-1], xs[1:]):
        fill("office", a + 0.07, b - 0.07, 29.36, yn, lv)
    fill("meet", 11.42, 16.47, 29.36, yn, lv)
    # west office column (the notch room is a meeting room)
    for (a, b), k in zip(zip(wb[:-1], wb[1:]), ["office", "office", "meet"] + ["office"] * 4):
        fill(k, xr_in(a, b)[0], 0.35, a + 0.07, b - 0.07, lv, ext="w")
    # inner block
    fill("office", 2.19, 5.83, 20.27, 23.83, lv)
    fill("office", 2.19, 5.83, 23.97, 27.66, lv)
    fill("conf", 5.97, 14.78, 20.27, 27.66, lv)
    fill("meet", 11.07, 14.78, 16.67, 20.13, lv)
    fill("bench", 2.2, 10.93, 14.44, 20.13, lv)
    fill("lounge", 2.2, 13.0, 10.07, 14.37, lv)
    fill("bench", 2.2, 10.93, 2.26, 10.0, lv, turn=True)
    fill("store", 11.07, 14.78, 2.26, 4.6, lv)
    # south (plan E): two west teaching labs (butcher-block benches, stools on the east side facing the
    # west windows; ennead_dsc6339), an inner classroom, a lab around the south core, the large
    # classroom, a south-west classroom and a conference room
    fill("tlab", xr_in(-3.93, 2.12)[0], 5.43, -3.93, 2.12, lv, ext="w", turn=True)
    fill("class", 5.57, 14.78, -3.93, 2.12, lv, side="x1")
    fill("tlab", xr_in(-15.23, -4.07)[0], 7.13, -15.23, -4.07, lv, ext="w", turn=True)
    fill("lab", 7.27, 14.78, -15.23, -4.07, lv, side="x1")
    fill("class", xr_in(-27.23, -15.37)[0], 14.78, -27.23, -15.37, lv, ext="w")
    fill("class", xr_in(YS_S, -27.37)[0], 9.38, YS_S, -27.37, lv, side="x1", ext="w")
    fill("conf", 9.52, 14.78, YS_S, -27.37, lv)
    # inner and cross corridors (the east corridor is lit by the loop in build_interior)
    lp = part("Interior | L4 light fixtures")
    fixtures(lp, 0.5, 2.05, 2.4, 27.6, z1, dx=1.5, dy=3.0)
    fixtures(lp, W(28.5) + 0.3, 14.7, 27.85, 29.2, z1, dy=1.3, along="x")
    ROOMS.append((4, "corridor", 14.92, 16.47, YS_S, 29.29))
    ROOMS.append((4, "corridor", 0.49, 2.05, 2.26, 27.73))
    ROOMS.append((4, "corridor", round(W(28.5), 2), 14.85, 27.8, 29.22))
    east_band(lv, [YS_S, -31.1, -24.8, -18.5, -15.2, -9.7, -3.75, 2.475, 8.7, 14.15, 17.05, 20.4, 23.15,
                   26.0], ["office"] * 4 + ["study"] + ["office"] * 3 + ["study"] + ["office"] * 4)


def build_l5():
    """L5 (plan F): two west classrooms (operable partition at y -16.81), a lab, a Nuclear Engineering
    lab that takes in the west notch (y 8.6..19.75) with an enclosed shielded room (double door) against
    its north wall, a second Nuclear Engineering lab and a north classroom off a wide corridor (wall
    x 13.0 south of y 8.6, 12.9 then a jog at y 13.5 to 13.8 along the merged lab, 13.6 at the second
    lab and 14.15 at the north classroom, where it meets the north slot glazing on its mid mullion);
    two grey service cores; east offices, a lab, a meeting room and study alcoves. Plan F shows no
    furniture in the corridor."""
    lv, z0, z1 = 4, LV[4], ceil_of(4)
    cores(lv, [(10.6, 12.93, 5.2, 8.3), (10.6, 12.93, -10.6, -7.6)])
    SH = (-0.55, 6.45, 16.95, 19.68)         # shielded room inside the merged lab (dark blue on plan F)
    CORES[lv].append((SH[0] - 0.07, SH[1] + 0.07, SH[2] - 0.07, SH[3]))
    west_zone(lv, [YS_S, -16.81, 2.186, 8.6, 13.5, 19.75, 26.171, YS_N],
              ["class", "class", "lab", "nuclab", "nuclab", "nuclab", "class"],
              xe=[13.0, 13.0, 13.0, 12.9, 13.8, 13.6, 14.15], open_at={3},
              dmap={0: [(-31.5, -30.5), (-18.4, -17.4)], 1: [(-15.6, -14.6), (-9.6, -8.6), (0.6, 1.6)],
                    2: [(3.6, 4.6), (6.25, 7.25)], 3: [(10.1, 11.1)], 4: [(18.4, 19.4)]})
    pw = part("Interior | L5 partitions")
    pwall(pw, "x", SH[2], SH[0], SH[1], z0, z1, doors=[(3.15, 4.65)])
    for x in SH[:2]:
        pwall(pw, "y", x, SH[2], SH[3], z0, z1)
    place("lab bench", "Interior | L5 shielded room lab bench", 2.0, 18.75, z0)
    ROOMS.append((5, "shielded lab room (estimate)", SH[0], SH[1], SH[2], SH[3]))
    east_band(lv, [YS_S, -31.1, -24.8, -18.5, -15.2, -9.7, 5.7, 8.7, 14.15, 20.4, 23.15, 26.0],
              ["office"] * 4 + ["study", "lab", "office", "study", "meet", "office", "office"])
    for (a, b), x_ in zip([(YS_S, 8.6), (8.6, 13.5), (13.5, 19.75), (19.75, 26.171), (26.171, YS_N)],
                          [13.0, 12.9, 13.8, 13.6, 14.15]):
        ROOMS.append((5, "corridor", round(x_ + 0.07, 2), 16.47, round(a, 2), round(b, 2)))


# ---------------------------------------------------------------- furniture prototypes
def chair(p, mat, cx, cy, back, h=0.45):
    """chair geometry inside a prototype: back = +-1 puts the backrest on the +-y side, +-2 on +-x"""
    D = MAT["dark"]
    box(p, mat, cx - 0.21, cy - 0.21, h - 0.04, cx + 0.21, cy + 0.21, h)
    if abs(back) == 1:
        yb = cy + 0.19 * back
        box(p, mat, cx - 0.20, yb - 0.02, h, cx + 0.20, yb + 0.02, h + 0.40, skip=("-z",))
    else:
        xb = cx + 0.19 * back / 2
        box(p, mat, xb - 0.02, cy - 0.20, h, xb + 0.02, cy + 0.20, h + 0.40, skip=("-z",))
    for sx in (-0.17, 0.17):
        for sy in (-0.17, 0.17):
            box(p, D, cx + sx - 0.015, cy + sy - 0.015, 0.0, cx + sx + 0.015, cy + sy + 0.015, h - 0.04,
                skip=("+z",))


def make_protos():
    """shared meshes for repeated furniture; front faces -y, floor at z = 0"""
    D, S = MAT["dark"], MAT["steel"]
    p = proto("desk set")
    box(p, MAT["table"], -0.8, -0.05, 0.71, 0.8, 0.70, 0.74)
    box(p, D, -0.78, 0.0, 0.0, -0.74, 0.65, 0.71)
    box(p, D, 0.74, 0.0, 0.0, 0.78, 0.65, 0.71)
    box(p, D, -0.74, 0.60, 0.30, 0.74, 0.62, 0.71)
    box(p, D, -0.12, 0.46, 0.74, 0.12, 0.56, 0.75)
    box(p, D, -0.02, 0.47, 0.75, 0.02, 0.50, 1.0)
    box(p, MAT["screen_av"], -0.3, 0.44, 0.88, 0.3, 0.47, 1.22)
    box(p, MAT["fabric"], -0.24, -0.70, 0.43, 0.24, -0.26, 0.49)
    box(p, MAT["fabric"], -0.22, -0.74, 0.49, 0.22, -0.68, 0.96)
    box(p, D, -0.025, -0.505, 0.05, 0.025, -0.455, 0.43)
    box(p, D, -0.28, -0.51, 0.0, 0.28, -0.45, 0.05)
    box(p, D, -0.03, -0.76, 0.0, 0.03, -0.20, 0.05)
    p = proto("class table group")
    box(p, MAT["table"], -0.9, -0.45, 0.72, 0.9, 0.45, 0.75)
    for sx in (-0.85, 0.85):
        for sy in (-0.40, 0.40):
            box(p, D, sx - 0.02, sy - 0.02, 0.0, sx + 0.02, sy + 0.02, 0.72, skip=("+z",))
    for cx in (-0.6, 0.0, 0.6):
        chair(p, MAT["chair_blue"], cx, -0.72, -1)
        chair(p, MAT["chair_blue"], cx, 0.72, 1)
    p = proto("lab bench")
    box(p, D, -1.70, -0.62, 0.0, 1.70, 0.62, 0.10, skip=("+z",))
    box(p, MAT["cabinet"], -1.75, -0.70, 0.10, 1.75, 0.70, 0.86, skip=("+z",))
    box(p, MAT["epoxy"], -1.8, -0.75, 0.86, 1.8, 0.75, 0.90)
    for x in (-1.6, 0.0, 1.6):
        box(p, S, x - 0.03, -0.03, 0.90, x + 0.03, 0.03, 1.75)
    for z in (1.24, 1.58):
        box(p, MAT["cabinet"], -1.7, -0.16, z, 1.7, 0.16, z + 0.03)
    for y in (-0.705, 0.705):
        for x in (-0.875, 0.0, 0.875):
            box(p, D, x - 0.006, y - 0.004, 0.16, x + 0.006, y + 0.004, 0.80)
    p = proto("fume hood")
    box(p, MAT["cabinet"], -0.9, -0.40, 0.0, 0.9, 0.45, 2.4)
    box(p, D, -0.78, -0.43, 0.95, 0.78, -0.40, 1.85)
    box(p, MAT["epoxy"], -0.82, -0.47, 0.86, 0.82, -0.40, 0.92)
    box(p, S, -0.6, -0.47, 1.85, 0.6, -0.43, 1.90)
    box(p, D, -0.9, -0.42, 2.15, 0.9, -0.40, 2.35)
    for nm, mt in (("sofa, orange", MAT["orange"]), ("sofa, blue", MAT["blue_fab"])):
        p = proto(nm)
        box(p, D, -0.95, -0.36, 0.0, 0.95, 0.36, 0.08)
        box(p, mt, -1.0, -0.42, 0.08, 1.0, 0.42, 0.42)
        box(p, mt, -1.0, 0.20, 0.42, 1.0, 0.42, 0.80, skip=("-z",))
        for sx in (-1.0, 0.85):
            box(p, mt, sx, -0.42, 0.42, sx + 0.15, 0.20, 0.62, skip=("-z",))
    p = proto("low table")
    box(p, MAT["wood"], -0.6, -0.3, 0.36, 0.6, 0.3, 0.40)
    for sx in (-0.55, 0.55):
        for sy in (-0.25, 0.25):
            box(p, D, sx - 0.02, sy - 0.02, 0.0, sx + 0.02, sy + 0.02, 0.36, skip=("+z",))
    p = proto("conference table, 8 seats")
    box(p, MAT["wood"], -1.5, -0.55, 0.72, 1.5, 0.55, 0.76)
    for sx in (-0.85, 0.85):
        box(p, D, sx - 0.12, -0.25, 0.0, sx + 0.12, 0.25, 0.72, skip=("+z",))
    for cx in (-1.1, -0.37, 0.37, 1.1):
        chair(p, MAT["fabric"], cx, -0.85, -1, h=0.46)
        chair(p, MAT["fabric"], cx, 0.85, 1, h=0.46)
    p = proto("conference table, 6 seats")
    box(p, MAT["wood"], -1.15, -0.5, 0.72, 1.15, 0.5, 0.76)
    for sx in (-0.7, 0.7):
        box(p, D, sx - 0.1, -0.22, 0.0, sx + 0.1, 0.22, 0.72, skip=("+z",))
    for cx in (-0.75, 0.0, 0.75):
        chair(p, MAT["fabric"], cx, -0.8, -1, h=0.46)
        chair(p, MAT["fabric"], cx, 0.8, 1, h=0.46)
    p = proto("conference table, 14 seats")
    box(p, MAT["wood"], -2.7, -0.7, 0.72, 2.7, 0.7, 0.76)
    for sx in (-1.8, 0.0, 1.8):
        box(p, D, sx - 0.15, -0.3, 0.0, sx + 0.15, 0.3, 0.72, skip=("+z",))
    for cx in (-2.25, -1.35, -0.45, 0.45, 1.35, 2.25):
        chair(p, MAT["fabric"], cx, -1.0, -1, h=0.46)
        chair(p, MAT["fabric"], cx, 1.0, 1, h=0.46)
    chair(p, MAT["fabric"], -2.98, 0.0, -2, h=0.46)
    chair(p, MAT["fabric"], 2.98, 0.0, 2, h=0.46)
    p = proto("workbench")
    box(p, MAT["wood"], -1.2, -0.45, 0.86, 1.2, 0.45, 0.92)
    for sx in (-1.15, 1.15):
        for sy in (-0.40, 0.40):
            box(p, S, sx - 0.025, sy - 0.025, 0.0, sx + 0.025, sy + 0.025, 0.86, skip=("+z",))
    box(p, S, -1.15, -0.40, 0.15, 1.15, 0.40, 0.18)
    box(p, MAT["cabinet"], -1.2, 0.41, 0.92, 1.2, 0.45, 1.70)
    # r03 (review r02): the machine-cell placeholders are replaced by a south-end machine shop (engine lathes
    # and knee mills, ennead_int0028) and timber wall frames lying on the floor mid-bay (bsa_n248); sizes typical
    p = proto("engine lathe")                  # bed along x, 2.4 m long
    box(p, MAT["machine"], -1.15, -0.32, 0.0, -0.55, 0.32, 0.85, skip=("-z",))     # headstock cabinet
    box(p, MAT["machine"], 0.65, -0.32, 0.0, 1.15, 0.32, 0.85, skip=("-z",))       # tailstock cabinet
    box(p, MAT["cabinet"], -0.55, -0.30, 0.18, 0.65, 0.30, 0.24)                   # chip pan
    box(p, D, -1.15, -0.18, 0.85, 1.15, 0.18, 1.00)                                # bed ways
    box(p, MAT["machine"], -1.20, -0.30, 1.00, -0.62, 0.30, 1.48)                  # headstock
    cyl(p, D, (-0.62, 0.0, 1.22), (-0.50, 0.0, 1.22), 0.13, seg=16)               # chuck
    box(p, MAT["machine"], -0.15, -0.26, 1.00, 0.15, 0.26, 1.15)                   # carriage / apron
    box(p, D, -0.06, -0.08, 1.15, 0.06, 0.08, 1.24)                                # tool post
    box(p, MAT["machine"], 0.78, -0.13, 1.00, 1.05, 0.13, 1.30)                    # tailstock
    box(p, MAT["yellow"], -0.55, 0.30, 1.30, -0.05, 0.33, 1.60)                    # chuck guard
    p = proto("knee mill")                     # column at +y, table along x
    box(p, MAT["machine"], -0.32, -0.05, 0.0, 0.32, 0.55, 0.12, skip=("-z",))      # base
    box(p, MAT["machine"], -0.22, 0.10, 0.12, 0.22, 0.50, 1.75)                    # column
    box(p, MAT["machine"], -0.25, -0.30, 0.55, 0.25, 0.12, 0.92)                   # knee
    box(p, MAT["machine"], -0.20, -0.30, 0.92, 0.20, 0.05, 1.00)                   # saddle
    box(p, D, -0.65, -0.32, 1.00, 0.65, -0.05, 1.06)                               # table
    box(p, MAT["machine"], -0.13, -0.45, 1.75, 0.13, 0.48, 1.95)                   # ram
    box(p, MAT["machine"], -0.14, -0.52, 1.30, 0.14, -0.24, 1.75)                  # head
    cyl(p, D, (0.0, -0.38, 1.12), (0.0, -0.38, 1.30), 0.04, seg=10)              # quill
    p = proto("timber wall frame stack")       # three 2x4 stud frames 2.4 x 3.6 m lying flat on dunnage
    W_ = MAT["wood"]
    for yy in (-1.3, 0.0, 1.3):
        box(p, W_, -1.25, yy - 0.05, 0.0, 1.25, yy + 0.05, 0.10)
    for k in range(3):
        z0_ = 0.10 + k * 0.09
        for sx in (-1.2, 1.2):
            box(p, W_, sx - 0.04, -1.8, z0_, sx + 0.04, 1.8, z0_ + 0.088)
        for sy in (-1.78, 1.78):
            box(p, W_, -1.16, sy - 0.02, z0_, 1.16, sy + 0.02, z0_ + 0.088)
        y = -1.37
        while y < 1.6:
            box(p, W_, -1.16, y - 0.02, z0_, 1.16, y + 0.02, z0_ + 0.088)
            y += 0.406
    p = proto("lobby bench")      # Nelson-style slatted maple platform bench 1.93 x 0.47 x 0.39 (research 5aaf6ba9)
    for k in range(9):
        y0 = -0.235 + k * 0.05375
        box(p, MAT["maple"], -0.965, y0, 0.355, 0.965, y0 + 0.04, 0.39)
    for sx in (-0.80, 0.0, 0.80):
        box(p, MAT["maple"], sx - 0.03, -0.215, 0.32, sx + 0.03, 0.215, 0.355, skip=("+z",))
    for sx in (-0.80, 0.80):
        for sy in (-1.0, 1.0):
            # r03 final: the splayed leg ends 0.02 above the floor on a flat foot, so no corner dips below z 0
            bar(p, D, (sx, sy * 0.15, 0.325), (sx * 1.04, sy * 0.197, 0.02), 0.022)
            box(p, D, sx * 1.04 - 0.016, sy * 0.197 - 0.016, 0.0, sx * 1.04 + 0.016, sy * 0.197 + 0.016, 0.02)
    p = proto("commons table")
    box(p, MAT["table"], -0.6, -0.6, 0.72, 0.6, 0.6, 0.75)
    box(p, D, -0.04, -0.04, 0.05, 0.04, 0.04, 0.72)
    box(p, D, -0.3, -0.3, 0.0, 0.3, 0.3, 0.05)
    chair(p, MAT["chair_green"], 0.0, -0.82, -1)
    chair(p, MAT["chair_green"], 0.0, 0.82, 1)
    chair(p, MAT["chair_green"], -0.82, 0.0, -2)
    chair(p, MAT["chair_green"], 0.82, 0.0, 2)
    p = proto("bench desks, 4 seats")          # benching: two desks a side, back to back, centre screen
    box(p, MAT["table"], -1.1, -0.6, 0.71, 1.1, 0.6, 0.74)
    box(p, MAT["fabric"], -1.1, -0.015, 0.74, 1.1, 0.015, 1.12)
    for sx in (-1.07, 1.07):
        box(p, D, sx - 0.02, -0.57, 0.0, sx + 0.02, 0.57, 0.71, skip=("+z",))
    box(p, D, -1.05, -0.02, 0.32, 1.05, 0.02, 0.71)
    for sx in (-0.55, 0.55):
        for sg in (-1, 1):
            box(p, MAT["screen_av"], sx - 0.26, sg * 0.25 - 0.012, 0.86, sx + 0.26, sg * 0.25 + 0.012, 1.16)
            box(p, D, sx - 0.02, sg * 0.21 - 0.01, 0.74, sx + 0.02, sg * 0.21 + 0.01, 0.88)
            chair(p, MAT["fabric"], sx, sg * 0.95, sg)
    p = proto("round table, 4 seats")
    cyl(p, MAT["table"], (0.0, 0.0, 0.72), (0.0, 0.0, 0.75), 0.45, seg=16)
    cyl(p, D, (0.0, 0.0, 0.03), (0.0, 0.0, 0.72), 0.035, seg=8)
    cyl(p, D, (0.0, 0.0, 0.0), (0.0, 0.0, 0.03), 0.25, seg=12)
    for cx, cy, b in ((0.0, -0.68, -1), (0.0, 0.68, 1), (-0.68, 0.0, -2), (0.68, 0.0, 2)):
        chair(p, MAT["chair_green"], cx, cy, b)
    p = proto("cafe table, 2 seats")
    cyl(p, MAT["table"], (0.0, 0.0, 0.72), (0.0, 0.0, 0.75), 0.35, seg=16)
    cyl(p, D, (0.0, 0.0, 0.03), (0.0, 0.0, 0.72), 0.03, seg=8)
    cyl(p, D, (0.0, 0.0, 0.0), (0.0, 0.0, 0.03), 0.22, seg=12)
    for cy, b in ((-0.62, -1), (0.62, 1)):
        chair(p, MAT["chair_green"], 0.0, cy, b)
    p = proto("storage rack")
    for sx in (-1.17, 1.17):
        for sy in (-0.27, 0.27):
            box(p, MAT["chair_blue"], sx - 0.03, sy - 0.03, 0.0, sx + 0.03, sy + 0.03, 2.2)
    for zz in (0.12, 0.85, 1.55, 2.12):
        box(p, MAT["orange"], -1.14, -0.29, zz, 1.14, -0.25, zz + 0.08)
        box(p, MAT["orange"], -1.14, 0.25, zz, 1.14, 0.29, zz + 0.08)
        box(p, S, -1.14, -0.25, zz + 0.05, 1.14, 0.25, zz + 0.07)
    for bx, bz in ((-0.6, 0.19), (0.5, 0.92), (-0.3, 1.62)):
        box(p, MAT["wood"], bx - 0.35, -0.22, bz, bx + 0.35, 0.22, bz + 0.4, skip=("-z",))
    p = proto("study bench")
    box(p, MAT["wood"], -1.5, -0.3, 0.97, 1.5, 0.3, 1.0)
    for sx in (-1.45, 1.45):
        box(p, D, sx - 0.03, -0.27, 0.0, sx + 0.03, 0.27, 0.97, skip=("+z",))
    box(p, S, -1.42, -0.24, 0.24, 1.42, -0.20, 0.28)
    p = proto("study seat")
    box(p, MAT["chair_blue"], -0.18, -0.18, 0.70, 0.18, 0.18, 0.75)
    box(p, D, -0.025, -0.025, 0.03, 0.025, 0.025, 0.70)
    box(p, D, -0.2, -0.2, 0.0, 0.2, 0.2, 0.03)
    p = proto("display screen")
    box(p, MAT["screen_av"], -1.0, -0.03, 0.0, 1.0, 0.03, 1.15)
    p = proto("teaching station")
    box(p, MAT["cabinet"], -0.6, -0.3, 0.0, 0.6, 0.3, 0.95, skip=("+z",))
    box(p, MAT["table"], -0.62, -0.32, 0.95, 0.62, 0.32, 0.98)
    box(p, MAT["screen_av"], -0.25, -0.10, 0.98, 0.25, -0.07, 1.30)
    p = proto("banquette set")                 # notch alcove (bsa_n292): wall banquette, table, two chairs
    for sx in (-0.68, 0.68):
        for sy in (0.24, 0.74):
            box(p, D, sx - 0.015, sy - 0.015, 0.0, sx + 0.015, sy + 0.015, 0.20, skip=("+z",))
    box(p, MAT["chair_blue"], -0.72, 0.20, 0.20, 0.72, 0.66, 0.45)
    box(p, MAT["blue_fab"], -0.72, 0.66, 0.20, 0.72, 0.78, 0.95)
    box(p, MAT["table"], -0.70, -0.38, 0.72, 0.70, 0.24, 0.75)
    cyl(p, D, (0.0, -0.07, 0.03), (0.0, -0.07, 0.72), 0.04, seg=8)
    box(p, D, -0.30, -0.30, 0.0, 0.30, 0.16, 0.03)
    for sx in (-0.40, 0.40):
        # Open white backs and bent tubular legs in bsa_n292.
        white = MAT["rail_white"]
        box(p, white, sx-.20, -.82, .43, sx+.20, -.42, .46)
        for side in (-1,1):
            for y, foot in ((-.79,-.86),(-.45,-.39)):
                cyl(p, white, (sx+.185*side,foot,.008), (sx+.16*side,y,.43), .012, seg=8)
            bar(p, white, (sx+.19*side,-.81,.46), (sx+.19*side,-.89,.86), .018)
        for i in range(13):
            z = .49+.029*i
            y = -.81-.2*(z-.46)
            bar(p, white, (sx-.19,y,z), (sx+.19,y,z), .016)
    p = proto("lounge group, 4 chairs")        # notch alcove (Plan B): four lounge chairs round a side table
    cyl(p, MAT["table"], (0.0, 0.0, 0.50), (0.0, 0.0, 0.53), 0.22, seg=16)
    cyl(p, D, (0.0, 0.0, 0.02), (0.0, 0.0, 0.50), 0.025, seg=8)
    cyl(p, D, (0.0, 0.0, 0.0), (0.0, 0.0, 0.02), 0.18, seg=12)
    F = MAT["blue_fab"]
    for cx, cy, bx, by in ((0.0, -0.62, 0, -1), (0.0, 0.62, 0, 1), (-0.62, 0.0, -1, 0), (0.62, 0.0, 1, 0)):
        box(p, F, cx - 0.27, cy - 0.27, 0.12, cx + 0.27, cy + 0.27, 0.42)
        if by:
            yb = cy + by * 0.22
            box(p, F, cx - 0.27, yb - 0.05, 0.42, cx + 0.27, yb + 0.05, 0.78, skip=("-z",))
            for sx in (-0.23, 0.23):
                box(p, F, cx + sx - 0.04, cy - 0.27, 0.42, cx + sx + 0.04, cy + 0.27, 0.60, skip=("-z",))
        else:
            xb = cx + bx * 0.22
            box(p, F, xb - 0.05, cy - 0.27, 0.42, xb + 0.05, cy + 0.27, 0.78, skip=("-z",))
            for sy in (-0.23, 0.23):
                box(p, F, cx - 0.27, cy + sy - 0.04, 0.42, cx + 0.27, cy + sy + 0.04, 0.60, skip=("-z",))
        for sx in (-0.22, 0.22):
            for sy in (-0.22, 0.22):
                box(p, D, cx + sx - 0.015, cy + sy - 0.015, 0.0, cx + sx + 0.015, cy + sy + 0.015, 0.12,
                    skip=("+z",))
    p = proto("teaching lab bench")            # teaching lab (ennead_dsc6339): butcher-block top, shelf, stools
    WH = MAT["rail_white"]
    box(p, MAT["butcher"], -1.80, -0.45, 0.88, 1.80, 0.45, 0.93)
    for sx in (-1.74, 1.74):
        for sy in (-0.39, 0.39):
            box(p, WH, sx - 0.025, sy - 0.025, 0.0, sx + 0.025, sy + 0.025, 0.88, skip=("+z",))
        box(p, WH, sx - 0.02, -0.37, 0.14, sx + 0.02, 0.37, 0.18)
    box(p, WH, -1.72, -0.02, 0.14, 1.72, 0.02, 0.18)
    for sx in (-1.2, 1.2):
        box(p, WH, sx - 0.025, 0.33, 0.93, sx + 0.025, 0.38, 1.62)
    box(p, WH, -1.45, 0.18, 1.40, 1.45, 0.44, 1.43)
    for bx, bw, bh in ((-0.95, 0.42, 0.17), (-0.25, 0.36, 0.14), (0.55, 0.44, 0.19)):
        box(p, MAT["machine"], bx - bw/2, .20, 1.43, bx + bw/2, .42, 1.43 + bh, skip=("-z",))
        box(p, MAT["screen_av"], bx-bw*.44, .193, 1.45, bx+.02, .20, 1.41+bh)
        for k in range(3):
            x = bx + .065 + k*.035
            cyl(p, D, (x,.179,1.49), (x,.20,1.49), .012, seg=10)
    for mx in (-0.55, 0.65):
        box(p, MAT["screen_av"], mx - 0.27, 0.10, 1.02, mx + 0.27, 0.13, 1.34)
        box(p, D, mx - 0.02, 0.13, 0.93, mx + 0.02, 0.16, 1.10)
        box(p, D, mx - 0.12, 0.08, 0.93, mx + 0.12, 0.22, 0.94)
    for sx in (-0.8, 0.8):
        chair(p, WH, sx, -0.74, -1, h=0.64)


# ---------------------------------------------------------------- interior assembly
def build_interior():
    IN[:] = offset_in(MAIN, [t - 0.02 for t in main_t()])
    build_slabs(IN)
    build_projection_interior(IN)
    build_stair()
    build_high_bay()
    build_l1_commons()
    build_l2()
    build_l3()
    build_l4()
    build_l5()
    # east corridor fixtures: (west edge, north end) per level, from the plan corridor lines
    for lv, (x0, y1) in enumerate(((13.95, 25.8), (14.55, 27.4), (14.05, 32.0), (14.95, 29.2), (13.15, 8.4))):
        fixtures(part("Interior | L%d light fixtures" % (lv + 1)), x0, 16.4, YS_S + 0.4, y1, ceil_of(lv),
                 dx=2.6, dy=3.0)
    fixtures(part("Interior | L5 light fixtures"), 14.3, 16.4, 8.8, 32.0, ceil_of(4), dx=2.6, dy=3.0)
    out_dir = os.path.join(ROOT, "audit", BUILDING_ID, "second_pass", REVISION)
    os.makedirs(out_dir, exist_ok=True)
    rec = {"building_id": BUILDING_ID, "revision": REVISION,
           "note": "Room record written by the builder. Kinds and breaks follow interior_layout.md; "
                   "x0..x1 / y0..y1 are wall faces in the asset frame (m). Layout is a labelled estimate "
                   "except where interior_layout.md cites plan or photo evidence.",
           "rooms": [{"level": l, "kind": k, "x0": a, "x1": b, "y0": c, "y1": d} for (l, k, a, b, c, d) in ROOMS]}
    with open(os.path.join(out_dir, "interior_rooms.json"), "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1)


# ---------------------------------------------------------------- mesh assembly and save
def mesh_from_part(p, name):
    me = bpy.data.meshes.new(name)
    me.from_pydata(p.verts, [], p.faces)
    for n in p.mats:
        me.materials.append(MATS[n])
    me.polygons.foreach_set("material_index", p.fmat)
    try:
        me.polygons.foreach_set("use_smooth", p.fsmooth)
    except Exception:
        for poly, s in zip(me.polygons, p.fsmooth):
            poly.use_smooth = s
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.to_mesh(me)
    bm.free()
    me.update()
    return me


def fresh_scene():
    """Replace the factory scene with a newly created one. The factory scene's tool settings keep a
    grease-pencil brush asset reference ('brushes/essentials_brushes-gp_draw.blend/Brush/Pencil')
    that would otherwise be written into the asset (the first-pass file even linked that library)."""
    old = bpy.context.scene
    old.name = "factory scene (removed)"
    sc = bpy.data.scenes.new(SCENE)
    wm = bpy.context.window_manager
    if wm is not None:
        for win in wm.windows:
            win.scene = sc
    try:
        bpy.data.scenes.remove(old)
    except Exception as ex:
        print("factory scene kept:", ex)
    return sc


def task_lights(coll, root):
    """Estimated fixture output. Cluster adjacent strip lights for the campus scene."""
    def area(zone, x, y, z, power, width, length=None):
        lamp = bpy.data.lights.new("LMBS " + zone, "AREA")
        # Keep EEVEE virtual shadow maps proportional to fixture footprint.
        lamp.shadow_maximum_resolution = .20
        lamp.energy = power
        lamp.color = (1.0, .943, .865)
        lamp.shape = "RECTANGLE" if length else "DISK"
        lamp.size = width
        if length:
            lamp.size_y = length
        lamp.use_custom_distance = True
        lamp.cutoff_distance = 11 if z > 7 and zone in ("north commons", "high bay pendant") else 7
        obj = bpy.data.objects.new(lamp.name, lamp)
        coll.objects.link(obj)
        obj.parent = root
        obj.location = x, y, z

    for a, b in zip(HB_COLS_Y, HB_COLS_Y[1:]):
        y = (a+b)/2
        if not .4 < y < 3.6:
            for x in (.6, 4.3, 7.9):
                area("high bay pendant", x, y, ceil_of(1)-.27, 460, .43)
    for x in (-.6, 4.7):
        for y in (27.8, 30.7):
            area("north commons", x, y, ceil_of(1)-.10, 275, 1.65, 1.1)
    for y in (-14.3, 13.2):
        area("alcove task", 17.6, y, 3.27, 62, 1.18, .08)
        area("alcove wash", 18, y+(-2.3 if y>0 else 2.3), ceil_of(1)-.14, 275, 1.25, 1.25)
    for i in range(5):
        z = ceil_of(i)-.11
        area("NE stair landing", 18.3, 29.85, z, 90, 1.1, .45)
        for y in (-29,-22,-15,-8,-1,6,13,20,25):
            area("circulation", 15.5, y, z, 115, .5, 2.4)
        if i >= 2:
            for y in (-30,-25,-20,-16.5,-12.5,-7,-2,3.8,9,14.8,20,25,29):
                for x in (1.2,5.2,10.1):
                    area("upper rooms", x, y, z, 175, 1.15, 1.15)
        for y in (-30,-24,-18,-6,0,6,17,23):
            area("east rooms", 18.78, y, z, 165, 1.05, 1.05)
    for x in (1,5):
        area("meeting room", x, 33.94, 3.56, 60, 1.4, .4)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = fresh_scene()
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    try:
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
    except Exception:
        pass
    coll = bpy.data.collections.new(COLLECTION)
    sc.collection.children.link(coll)
    root = bpy.data.objects.new("AssetRoot", None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.0
    coll.objects.link(root)
    root["building_id"] = BUILDING_ID
    root["second_pass_revision"] = REVISION
    root["builder"] = "modular/buildings/build_lambertus_hall_second_pass.py"
    MAT.update(make_materials())
    build_exterior()
    build_interior()
    make_protos()
    nverts = 0
    nfaces = 0
    for name in PART_ORDER:
        p = PARTS[name]
        if not p.faces:
            continue
        me = mesh_from_part(p, name)
        nverts += len(me.vertices)
        nfaces += len(me.polygons)
        ob = bpy.data.objects.new(name, me)
        coll.objects.link(ob)
        ob.parent = root
    used = []
    for pr, _n, _l, _r in INST:
        if pr not in used:
            used.append(pr)
    pmesh = {}
    for pr in used:
        if pr not in PROTOS or not PROTOS[pr].faces:
            raise RuntimeError("missing furniture prototype: " + pr)
        pmesh[pr] = mesh_from_part(PROTOS[pr], "Proto | " + pr)
        nverts += len(pmesh[pr].vertices)
    counts = {}
    for _pr, nm, _l, _r in INST:
        counts[nm] = counts.get(nm, 0) + 1
    seen = {}
    for pr, nm, loc, rot in INST:
        if counts[nm] > 1:
            seen[nm] = seen.get(nm, 0) + 1
            obn = "%s %03d" % (nm, seen[nm])
        else:
            obn = nm
        ob = bpy.data.objects.new(obn, pmesh[pr])
        ob.location = loc
        ob.rotation_euler = (0.0, 0.0, rot)
        coll.objects.link(ob)
        ob.parent = root
    build_letters(root, coll)
    task_lights(coll, root)
    for lib in list(bpy.data.libraries):
        bpy.data.libraries.remove(lib)
    for br in list(bpy.data.brushes):
        try:
            bpy.data.brushes.remove(br)
        except Exception:
            pass
    try:
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    except Exception as ex:
        print("orphans_purge skipped:", ex)
    sc.view_layers[0].update()
    lo = [1e9, 1e9, 1e9]
    hi = [-1e9, -1e9, -1e9]
    nmesh = 0
    for ob in coll.all_objects:
        if ob.type != "MESH":
            continue
        nmesh += 1
        for c in ob.bound_box:
            w = ob.matrix_world @ Vector(c)
            for k in range(3):
                lo[k] = min(lo[k], w[k])
                hi[k] = max(hi[k], w[k])
    try:
        bpy.context.preferences.filepaths.save_version = 0
    except Exception:
        pass
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("LMBS_BUILD " + json.dumps({
        "out": OUT, "revision": REVISION, "objects": len(coll.all_objects), "mesh_objects": nmesh,
        "meshes": len(bpy.data.meshes), "materials": len(bpy.data.materials), "instances": len(INST),
        "rooms": len(ROOMS), "part_verts": nverts, "part_faces": nfaces,
        "libraries": len(bpy.data.libraries), "brushes": len(bpy.data.brushes),
        "scenes": [s.name for s in bpy.data.scenes],
        "bounds_min": [round(v, 3) for v in lo], "bounds_max": [round(v, 3) for v in hi]}))


if __name__ == "__main__":
    main()
