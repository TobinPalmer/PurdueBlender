"""Peirce Hall r03. Run with Blender --background --python <script> -- <r02.blend> <r02_sha256> <out.blend> <report.json>.

The exterior mesh helpers and evidence-checked roof layout are retained from
build_peirce_hall_second_pass_r02.py. See the r03 report for new source attribution.
"""
import bpy
import bmesh
import hashlib
import json
import math
import os
import sys

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if len(ARGV) < 4:
    raise SystemExit("usage: -- <base_blend> <expected_sha256> <out_blend> <report_json>")
BASE, BASE_SHA, OUT, REPORT = ARGV[0], ARGV[1].lower(), ARGV[2], ARGV[3]
REVISION = "r03"

COLL_NAME = "Asset_peirce_hall"
ROOT_NAME = "AssetRoot_peirce_hall"
INTERIOR_COLL = "Interior_Interpretive"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


got = sha256(BASE)
if got != BASE_SHA:
    raise SystemExit("base sha mismatch: %s != %s" % (got, BASE_SHA))
bpy.ops.wm.open_mainfile(filepath=BASE)

REPORT_DATA = {"revision": REVISION, "base": BASE, "base_sha256": got, "deleted": 0,
               "created": [], "interior_hidden": [], "interior_moved": [], "interior_reshaped": [],
               "notes": []}

coll = bpy.data.collections[COLL_NAME]
root = bpy.data.objects[ROOT_NAME]
interior_coll = bpy.data.collections.get(INTERIOR_COLL)


def coll_objects_recursive(c):
    out = list(c.objects)
    for ch in c.children:
        out.extend(coll_objects_recursive(ch))
    return out


interior_objs = set()
if interior_coll is not None:
    interior_objs.update(coll_objects_recursive(interior_coll))
for o in coll.objects:
    if o.name.startswith("Interpretive"):
        interior_objs.add(o)

# Replace the old exterior and schematic interior from the independently graded r02 asset.
for obj in list(coll.all_objects):
    if obj != root:
        bpy.data.objects.remove(obj, do_unlink=True)
for collection in list(coll.children):
    bpy.data.collections.remove(collection)
interior_coll = bpy.data.collections.new("Interior_Peirce")
coll.children.link(interior_coll)
root["interior_evidence"] = "F1 public CAD, F2/F3 documented uses and estimated partitions"
root["exterior_evidence"] = "OEP ground plan, Purdue Archives obliques, 3DEP LiDAR, GIS, and photographs"
# ---- materials -------------------------------------------------------------------------------
MATS = {}


def _setin(node, names, val):
    if isinstance(names, str):
        names = [names]
    for n in names:
        if n in node.inputs:
            try:
                node.inputs[n].default_value = val
                return True
            except Exception:
                pass
    return False


def _new_tree(name):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)
    return m, nt, out


def principled(name, color, rough=0.6, metal=0.0, spec=0.5):
    m, nt, out = _new_tree(name)
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    _setin(p, "Base Color", (color[0], color[1], color[2], 1.0))
    _setin(p, "Roughness", rough)
    _setin(p, "Metallic", metal)
    _setin(p, ["Specular IOR Level", "Specular"], spec)
    nt.links.new(p.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (color[0], color[1], color[2], 1.0)
    MATS[name] = m
    return m, nt, p


def world_uv(nt):
    """u = x*|ny| + y*|nx|, v = z  (world == asset local because the root is at identity)."""
    g = nt.nodes.new("ShaderNodeNewGeometry")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    sn = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(g.outputs["Position"], sp.inputs[0])
    nt.links.new(g.outputs["Normal"], sn.inputs[0])
    ax = nt.nodes.new("ShaderNodeMath"); ax.operation = "ABSOLUTE"
    ay = nt.nodes.new("ShaderNodeMath"); ay.operation = "ABSOLUTE"
    nt.links.new(sn.outputs[0], ax.inputs[0])
    nt.links.new(sn.outputs[1], ay.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"
    nt.links.new(sp.outputs[0], m1.inputs[0]); nt.links.new(ay.outputs[0], m1.inputs[1])
    nt.links.new(sp.outputs[1], m2.inputs[0]); nt.links.new(ax.outputs[0], m2.inputs[1])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"
    nt.links.new(m1.outputs[0], ad.inputs[0]); nt.links.new(m2.outputs[0], ad.inputs[1])
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(ad.outputs[0], cmb.inputs[0])
    nt.links.new(sp.outputs[2], cmb.inputs[1])
    return cmb.outputs[0]


def brick_material(name, c1, c2, mortar, bump=0.35):
    m, nt, p = principled(name, c1, rough=0.85, spec=0.3)
    vec = world_uv(nt)
    b = nt.nodes.new("ShaderNodeTexBrick")
    b.offset = 0.5
    b.offset_frequency = 2
    b.squash = 1.0
    b.squash_frequency = 2
    nt.links.new(vec, b.inputs["Vector"])
    _setin(b, "Color1", (c1[0], c1[1], c1[2], 1.0))
    _setin(b, "Color2", (c2[0], c2[1], c2[2], 1.0))
    _setin(b, "Mortar", (mortar[0], mortar[1], mortar[2], 1.0))
    _setin(b, "Scale", 1.0)
    _setin(b, "Mortar Size", 0.0042)    # r02b: joints ~16 % of the wall (P1-ORIG 15-17 %; 0.005 gave 19 %)
    _setin(b, "Mortar Smooth", 0.15)
    _setin(b, "Bias", 0.0)
    _setin(b, "Brick Width", 0.2127)
    _setin(b, "Row Height", 0.0677)
    # per-brick tone variation: noise on the same uv, multiplied into the colour
    nz = nt.nodes.new("ShaderNodeTexNoise")
    _setin(nz, "Scale", 9.0)
    _setin(nz, "Detail", 2.0)
    nt.links.new(vec, nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.86, 0.86, 0.86, 1.0)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    mul = nt.nodes.new("ShaderNodeVectorMath"); mul.operation = "MULTIPLY"
    nt.links.new(b.outputs["Color"], mul.inputs[0])
    nt.links.new(ramp.outputs["Color"], mul.inputs[1])
    nt.links.new(mul.outputs[0], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.invert = True
    _setin(bp, "Strength", bump)
    _setin(bp, "Distance", 0.006)
    nt.links.new(b.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    weathering = nt.nodes.new("ShaderNodeTexNoise")
    weathering.inputs["Scale"].default_value = 0.66
    nt.links.new(vec, weathering.inputs["Vector"])
    value = nt.nodes.new("ShaderNodeMapRange")
    value.inputs["To Min"].default_value = 0.93
    value.inputs["To Max"].default_value = 1.05
    nt.links.new(weathering.outputs["Fac"], value.inputs["Value"])
    weathered = nt.nodes.new("ShaderNodeVectorMath")
    weathered.operation = "SCALE"
    nt.links.new(mul.outputs["Vector"], weathered.inputs[0])
    nt.links.new(value.outputs["Result"], weathered.inputs["Scale"])
    nt.links.new(weathered.outputs["Vector"], p.inputs["Base Color"])
    return m


def glass_material(name, tint=(0.78, 0.82, 0.82)):
    m, nt, out = _new_tree(name)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    _setin(tr, "Color", (tint[0], tint[1], tint[2], 1.0))
    gl = nt.nodes.new("ShaderNodeBsdfPrincipled")
    _setin(gl, "Base Color", (0.01, 0.012, 0.014, 1.0))
    _setin(gl, "Roughness", 0.04)
    _setin(gl, ["Specular IOR Level", "Specular"], 1.0)
    fr = nt.nodes.new("ShaderNodeFresnel")
    _setin(fr, "IOR", 1.9)
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    lp = nt.nodes.new("ShaderNodeLightPath")
    tr2 = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mx2.inputs[0])
    nt.links.new(mx.outputs[0], mx2.inputs[1])
    nt.links.new(tr2.outputs[0], mx2.inputs[2])
    nt.links.new(mx2.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (0.2, 0.25, 0.28, 1.0)
    try:
        m.blend_method = "BLEND"
    except Exception:
        pass
    MATS[name] = m
    return m


# colours are linear RGB. r02 (review_r01 finding 2): wall average tuned to P1 (patch medians sRGB 163/97/83 and
# 171/103/82): 0.81 * brick * 0.93 (tone noise) + 0.19 * mortar * 0.93 = linear (0.35, 0.125, 0.088) = sRGB (160, 100, 85)
# r02b (P1-ORIG 1200 px, research answer 5): sunlit wall mean sRGB (161-173, 97-103, 82-88), warm sandy-tan mortar
# (188-195, 149-169, 131-158) at ~16 %: 0.93 * (0.84 * brick + 0.16 * mortar) = linear (0.377, 0.131, 0.087) = sRGB
# (165, 101, 83), R/G 1.63 (estimate: photo pixel values taken as albedo).
# r02b check against a render: the r01 p1_match render (same camera and lighting) over the r01 wall albedo gives a
# lighting factor E = (1.04, 1.053, 1.096) per channel (audit/peirce_hall/second_pass/tools/predict_p1_colours.py ->
# r02/colour_prediction_r01_basis.json); with E the values
# above would render at sRGB (168, 104, 87), G above the P1-ORIG range, so brick G/B were lowered ~8 %/5 %: albedo
# linear (0.377, 0.124, 0.085), predicted render sRGB (168, 101, 85) (estimate; confirm on the r02 p1_match render)
BRICK_C1 = (0.355, 0.082, 0.050)
BRICK_C2 = (0.413, 0.099, 0.061)
MORTAR = (0.52, 0.36, 0.28)
brick_material("Peirce2 brick", BRICK_C1, BRICK_C2, MORTAR)
principled("Peirce2 limestone", (0.59, 0.45, 0.37), rough=0.75, spec=0.35)    # P1-ORIG coping (205,185,175), sills
principled("Peirce2 pale base", (0.60, 0.57, 0.485), rough=0.8, spec=0.3)    # P1-ORIG base band mean (206,202,190); with E -> ~(207,203,192)
principled("Peirce2 unit light grey", (0.60, 0.61, 0.61), rough=0.4, metal=0.3)  # roof units read near-white (orthos)
principled("Peirce2 window frame white", (0.80, 0.80, 0.78), rough=0.45)
glass_material("Peirce2 glass")
principled("Peirce2 blind", (0.78, 0.76, 0.70), rough=0.7, spec=0.3)
principled("Peirce2 roof membrane", (0.155, 0.150, 0.127), rough=0.9, spec=0.3)   # aerial median sRGB ~110/108/100
principled("Peirce2 pale panel", (0.58, 0.56, 0.51), rough=0.8, spec=0.3)          # projection finish (aerial white band)
principled("Peirce2 metal grey", (0.40, 0.41, 0.42), rough=0.45, metal=0.5)
principled("Peirce2 louvre grey", (0.50, 0.51, 0.52), rough=0.55, metal=0.2)   # P1: light-grey screen
principled("Peirce2 door dark", (0.04, 0.04, 0.045), rough=0.5)
principled("Peirce2 concrete", (0.42, 0.41, 0.39), rough=0.9, spec=0.3)
principled("Peirce2 ceiling", (0.55, 0.55, 0.53), rough=0.9, spec=0.2)
principled("Peirce2 enclosure dark", (0.06, 0.06, 0.06), rough=0.9, spec=0.2)
principled("Peirce2 steel black", (0.025, 0.025, 0.027), rough=0.4, metal=0.6)


# ---- geometry helpers -------------------------------------------------------------------------
def surface_texture(name, color, roughness, scale, spread, micro_scale, depth, vector=None):
    mat, nt, shader = principled(name, color, rough=roughness)
    coord = vector(nt) if vector else nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    nt.links.new(coord, noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    for element, factor in zip(ramp.color_ramp.elements, (1.0 - spread, 1.0 + spread)):
        element.color = tuple(channel * factor for channel in color) + (1.0,)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], shader.inputs["Base Color"])
    micro = nt.nodes.new("ShaderNodeTexNoise")
    micro.inputs["Scale"].default_value = micro_scale
    nt.links.new(coord, micro.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.40
    bump.inputs["Distance"].default_value = depth
    nt.links.new(micro.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    return mat, nt, shader


surface_texture("Peirce2 limestone", (0.59, 0.45, 0.37), 0.75, 1.5, 0.14, 170, 0.006)
surface_texture("Peirce2 pale base", (0.60, 0.57, 0.485), 0.80, 1.7, 0.13, 150, 0.004)
surface_texture("Peirce2 roof membrane", (0.155, 0.150, 0.127), 0.90, 0.85, 0.30, 105, 0.005)
surface_texture("Peirce2 pale panel", (0.66, 0.60, 0.54), 0.78, 1.3, 0.08, 120, 0.002)
principled("Peirce3 shaft panel joints", (0.34, 0.30, 0.26), rough=0.69)
principled("Peirce3 dark cap flashing", (0.21, 0.17, 0.14), rough=0.58, metal=0.22)
principled("Peirce3 service door trim", (0.34, 0.32, 0.29), rough=0.54, metal=0.27)

def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


class Acc:
    """Accumulates polygons for one object (several materials allowed)."""

    def __init__(self, name):
        self.name = name
        self.v, self.f, self.m, self.mats = [], [], [], []

    def _mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def poly(self, pts, mat, normal=None):
        pts = [tuple(p) for p in pts]
        if normal is not None and len(pts) >= 3:
            # Newell normal (robust for concave polygons)
            nx = ny = nz = 0.0
            for i in range(len(pts)):
                a, b = pts[i], pts[(i + 1) % len(pts)]
                nx += (a[1] - b[1]) * (a[2] + b[2])
                ny += (a[2] - b[2]) * (a[0] + b[0])
                nz += (a[0] - b[0]) * (a[1] + b[1])
            if _dot((nx, ny, nz), normal) < 0:
                pts = list(reversed(pts))
        base = len(self.v)
        self.v.extend(pts)
        self.f.append(tuple(range(base, base + len(pts))))
        self.m.append(self._mi(mat))

    def box(self, x0, x1, y0, y1, z0, z1, mat, skip=()):
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        z0, z1 = min(z0, z1), max(z0, z1)
        if x1 - x0 < 1e-5 or y1 - y0 < 1e-5 or z1 - z0 < 1e-5:
            return
        P = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k])
        faces = {
            "-x": ([P(0, 0, 0), P(0, 1, 0), P(0, 1, 1), P(0, 0, 1)], (-1, 0, 0)),
            "+x": ([P(1, 0, 0), P(1, 1, 0), P(1, 1, 1), P(1, 0, 1)], (1, 0, 0)),
            "-y": ([P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1)], (0, -1, 0)),
            "+y": ([P(0, 1, 0), P(1, 1, 0), P(1, 1, 1), P(0, 1, 1)], (0, 1, 0)),
            "-z": ([P(0, 0, 0), P(1, 0, 0), P(1, 1, 0), P(0, 1, 0)], (0, 0, -1)),
            "+z": ([P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)], (0, 0, 1)),
        }
        for k, (pts, n) in faces.items():
            if k not in skip:
                self.poly(pts, mat, n)

    def ngon_slab(self, pts2d, z0, z1, mat_top, mat_bottom, sides_mat=None):
        top = [(x, y, z1) for x, y in pts2d]
        bot = [(x, y, z0) for x, y in pts2d]
        self.poly(top, mat_top, (0, 0, 1))
        self.poly(bot, mat_bottom, (0, 0, -1))
        if sides_mat:
            # outward side normals need the polygon orientation
            area = 0.0
            for i in range(len(pts2d)):
                a, b = pts2d[i], pts2d[(i + 1) % len(pts2d)]
                area += a[0] * b[1] - b[0] * a[1]
            ccw = area > 0
            for i in range(len(pts2d)):
                a, b = pts2d[i], pts2d[(i + 1) % len(pts2d)]
                dx, dy = b[0] - a[0], b[1] - a[1]
                n = (dy, -dx, 0) if ccw else (-dy, dx, 0)
                self.poly([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], sides_mat, n)

    def cyl(self, cx, cy, r, z0, z1, mat, n=16, cap_mat=None):
        ring = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        for i in range(n):
            a, b = ring[i], ring[(i + 1) % n]
            mid = ((a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy, 0)
            self.poly([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], mat, mid)
        self.poly([(x, y, z1) for x, y in ring], cap_mat or mat, (0, 0, 1))
        self.poly([(x, y, z0) for x, y in ring], cap_mat or mat, (0, 0, -1))

    def build(self, collection=None):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.v, [], self.f)
        for mn in self.mats:
            me.materials.append(MATS[mn])
        if self.f:
            me.polygons.foreach_set("material_index", self.m)
        # weld coincident vertices so shading/bevel-free boxes stay clean and the file small
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        bm.to_mesh(me)
        bm.free()
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        (collection or coll).objects.link(ob)
        ob.parent = root
        ob.matrix_parent_inverse.identity()
        REPORT_DATA["created"].append({"name": self.name, "verts": len(me.vertices), "faces": len(me.polygons),
                                        "materials": list(self.mats)})
        return ob


class Face:
    """An axis-aligned outer wall face.
    axis 'x': the face runs along x in the plane y = c; outward normal (0, n, 0).
    axis 'y': the face runs along y in the plane x = c; outward normal (n, 0, 0).
    Local coords: a = position along the axis (world x or y), z, d = depth inward from the outer plane."""

    def __init__(self, key, axis, c, n, a0, a1, z0=0.0, z1=11.15, T=0.40):
        self.key, self.axis, self.c, self.n = key, axis, c, n
        self.a0, self.a1, self.z0, self.z1, self.T = a0, a1, z0, z1, T

    def P(self, a, z, d):
        if self.axis == "x":
            return (a, self.c - self.n * d, z)
        return (self.c - self.n * d, a, z)

    @property
    def out(self):
        return (0, self.n, 0) if self.axis == "x" else (self.n, 0, 0)

    @property
    def inn(self):
        o = self.out
        return (-o[0], -o[1], -o[2])

    @property
    def along(self):
        return (1, 0, 0) if self.axis == "x" else (0, 1, 0)

    def lbox(self, acc, a0, a1, z0, z1, d0, d1, mat):
        p0, p1 = self.P(a0, z0, d0), self.P(a1, z1, d1)
        acc.box(p0[0], p1[0], p0[1], p1[1], p0[2], p1[2], mat)

    def lquad(self, acc, a0, a1, z0, z1, d, mat, facing_out=True):
        pts = [self.P(a0, z0, d), self.P(a1, z0, d), self.P(a1, z1, d), self.P(a0, z1, d)]
        acc.poly(pts, mat, self.out if facing_out else self.inn)

    def wall(self, acc, openings, mat="Peirce2 brick", inner_mat="Peirce2 ceiling"):
        """openings: dicts with a0, a1, z0, z1, depth (depth < T = blind recess)."""
        T = self.T
        acuts = sorted(set([self.a0, self.a1] + [o["a0"] for o in openings] + [o["a1"] for o in openings]))
        zcuts = sorted(set([self.z0, self.z1] + [o["z0"] for o in openings] + [o["z1"] for o in openings]))
        for i in range(len(acuts) - 1):
            for j in range(len(zcuts) - 1):
                ua, ub, za, zb = acuts[i], acuts[i + 1], zcuts[j], zcuts[j + 1]
                if ub - ua < 1e-6 or zb - za < 1e-6:
                    continue
                cu, cz = (ua + ub) / 2, (za + zb) / 2
                hit = None
                for o in openings:
                    if o["a0"] < cu < o["a1"] and o["z0"] < cz < o["z1"]:
                        hit = o
                        break
                if hit is None:
                    self.lquad(acc, ua, ub, za, zb, 0.0, mat, True)
                    self.lquad(acc, ua, ub, za, zb, T, inner_mat, False)
                elif hit["depth"] < T - 1e-6:
                    self.lquad(acc, ua, ub, za, zb, hit["depth"], mat, True)
                    self.lquad(acc, ua, ub, za, zb, T, inner_mat, False)
        al = self.along
        for o in openings:
            dep = o["depth"]
            a0, a1, z0, z1 = o["a0"], o["a1"], o["z0"], o["z1"]
            rv = o.get("reveal_mat", mat)
            # jambs (normals point into the opening)
            acc.poly([self.P(a0, z0, 0), self.P(a0, z0, dep), self.P(a0, z1, dep), self.P(a0, z1, 0)], rv, al)
            acc.poly([self.P(a1, z0, 0), self.P(a1, z0, dep), self.P(a1, z1, dep), self.P(a1, z1, 0)], rv,
                     (-al[0], -al[1], -al[2]))
            # head (normal down) and sill (normal up)
            acc.poly([self.P(a0, z1, 0), self.P(a1, z1, 0), self.P(a1, z1, dep), self.P(a0, z1, dep)], rv, (0, 0, -1))
            if z0 > self.z0 + 1e-6:
                acc.poly([self.P(a0, z0, 0), self.P(a1, z0, 0), self.P(a1, z0, dep), self.P(a0, z0, dep)], rv, (0, 0, 1))


# window detail constants
FD0, FD1 = 0.10, 0.17      # frame depth range behind the outer face
FW = 0.07                  # frame member width
MW = 0.024                 # muntin width
GLASS_D = 0.142            # inside the lower-sash members (0.13..0.17): no member face coincides with the glass
BLIND_D = 0.25


def muntins(face, acc, a0, a1, z0, z1, nx, ny, d0, d1):
    for i in range(1, nx):
        a = a0 + (a1 - a0) * i / nx
        face.lbox(acc, a - MW / 2, a + MW / 2, z0, z1, d0, d1, "Peirce2 window frame white")
    for j in range(1, ny):
        z = z0 + (z1 - z0) * j / ny
        face.lbox(acc, a0, a1, z - MW / 2, z + MW / 2, d0 + 0.003, d1 - 0.003, "Peirce2 window frame white")  # 3 mm shallower: no coincident faces at the crossings


def stone_sill(face, acc, a0, a1, z0, proj=0.06, h=0.09, top=0.025):
    face.lbox(acc, a0 - 0.06, a1 + 0.06, z0 - h, z0 + top, -proj, FD0, "Peirce2 limestone")


def double_hung(face, acc, ac, w, z0, z1, upper=(3, 2), lower=(3, 2), split=0.5, blind=0.0, upper_louvre=False):
    """White double-hung window in a through opening a0..a1 x z0..z1 (frame starts above the stone sill)."""
    a0, a1 = ac - w / 2, ac + w / 2
    zb = z0 + 0.025                     # sill top
    W = "Peirce2 window frame white"
    face.lbox(acc, a0 + FW, a1 - FW, z1 - FW, z1, FD0, FD1, W)    # head between the jambs (no coincident corner faces)
    face.lbox(acc, a0, a0 + FW, zb, z1, FD0, FD1, W)              # jambs, full height
    face.lbox(acc, a1 - FW, a1, zb, z1, FD0, FD1, W)
    face.lbox(acc, a0 + FW, a1 - FW, zb, zb + FW, FD0, FD1, W)    # bottom rail
    ia0, ia1, iz0, iz1 = a0 + FW, a1 - FW, zb + FW, z1 - FW
    zm = iz0 + (iz1 - iz0) * split
    face.lbox(acc, ia0, ia1, zm - 0.03, zm + 0.03, FD0 - 0.01, FD1, W)   # meeting rail
    # sash stiles (thin) give the double-hung read
    for k, (zz0, zz1, grid, dd) in enumerate(((zm + 0.03, iz1, upper, (FD0 - 0.005, FD0 + 0.035)),
                                              (iz0, zm - 0.03, lower, (FD0 + 0.03, FD1)))):
        face.lbox(acc, ia0, ia0 + 0.035, zz0, zz1, dd[0], dd[1], W)
        face.lbox(acc, ia1 - 0.035, ia1, zz0, zz1, dd[0], dd[1], W)
        if k == 0 and upper_louvre:
            # P1: one west ground window has a white louvred panel in the upper sash
            louvre_strips(face, acc, ia0 + 0.035, ia1 - 0.035, zz0, zz1, pitch=0.06, depth=0.04, rise=0.035,
                          d0=dd[0], mat=W)
            face.lquad(acc, ia0 + 0.035, ia1 - 0.035, zz0, zz1, GLASS_D + 0.01, W, True)
        else:
            muntins(face, acc, ia0 + 0.035, ia1 - 0.035, zz0, zz1, grid[0], grid[1], dd[0] + 0.005, dd[1] - 0.005)
    face.lquad(acc, ia0, ia1, iz0, iz1, GLASS_D, "Peirce2 glass", True)
    if blind > 0.0:
        drop = max(0.08, (iz1 - iz0) * min(1.0, blind))
        face.lquad(acc, ia0, ia1, iz1 - drop, iz1, BLIND_D, "Peirce2 blind", True)
        face.lbox(acc, ia0, ia1, iz1 - drop - 0.03, iz1 - drop, BLIND_D - 0.01, BLIND_D + 0.01, "Peirce2 blind")
    stone_sill(face, acc, a0, a1, z0)


def blind_panel(face, acc, ac, w, z0, z1):
    """Recessed blind brick panel (the opening itself is cut 0.10 deep by Face.wall) with a stone sill."""
    face.lbox(acc, ac - w / 2 - 0.06, ac + w / 2 + 0.06, z0 - 0.09, z0 + 0.025, -0.06, 0.10, "Peirce2 limestone")


def louvre_strips(face, acc, a0, a1, z0, z1, pitch=0.10, depth=0.08, rise=0.06, d0=0.0, mat="Peirce2 louvre grey"):
    n = max(1, int((z1 - z0) / pitch))
    for k in range(n):
        z = z0 + k * pitch
        p = [face.P(a0, z, d0), face.P(a1, z, d0), face.P(a1, z + rise, d0 + depth), face.P(a0, z + rise, d0 + depth)]
        # outward-and-up facing slat
        o = face.out
        acc.poly(p, mat, (o[0], o[1], 1.0))


def door_with_louvre(face, acc, ac, w, z_top, z_split=0.95):
    """r02, PS-SIGN full-resolution crop: head level with the window heads (~2.05 m), a broad white surround, a white
    panel with a louvre over the upper half, dark below (~0.95 m)."""
    a0, a1 = ac - w / 2, ac + w / 2
    W = "Peirce2 window frame white"
    S = 0.10                                                                     # surround width
    face.lbox(acc, a0 + S, a1 - S, z_top - S, z_top, FD0 - 0.06, FD1, W)        # head between the jambs
    face.lbox(acc, a0, a0 + S, 0.0, z_top, FD0 - 0.06, FD1, W)                  # jambs
    face.lbox(acc, a1 - S, a1, 0.0, z_top, FD0 - 0.06, FD1, W)
    face.lbox(acc, a0 + S, a1 - S, z_split, z_top - S, FD0 + 0.01, FD1 + 0.02, W)  # white upper panel
    louvre_strips(face, acc, a0 + S + 0.07, a1 - S - 0.07, 1.25, z_top - S - 0.10, pitch=0.06, depth=0.04,
                  rise=0.035, d0=FD0 - 0.02, mat=W)
    face.lbox(acc, a0 + S, a1 - S, 0.0, z_split, FD0 + 0.04, FD1 + 0.02, "Peirce2 door dark")


def bar(acc, p0, p1, r, mat):
    """Square-section bar between two points (for fence braces)."""
    d = _sub(p1, p0)
    L = math.sqrt(_dot(d, d))
    if L < 1e-6:
        return
    u = (d[0] / L, d[1] / L, d[2] / L)
    ref = (0, 0, 1) if abs(u[2]) < 0.9 else (1, 0, 0)
    a = _cross(u, ref)
    la = math.sqrt(_dot(a, a)); a = (a[0] / la * r, a[1] / la * r, a[2] / la * r)
    b = _cross(u, a)
    lb = math.sqrt(_dot(b, b)); b = (b[0] / lb * r, b[1] / lb * r, b[2] / lb * r)
    corners = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    ring0 = [(p0[0] + s * a[0] + t * b[0], p0[1] + s * a[1] + t * b[1], p0[2] + s * a[2] + t * b[2]) for s, t in corners]
    ring1 = [(p1[0] + s * a[0] + t * b[0], p1[1] + s * a[1] + t * b[1], p1[2] + s * a[2] + t * b[2]) for s, t in corners]
    for i in range(4):
        j = (i + 1) % 4
        mid = tuple((ring0[i][k] + ring0[j][k]) / 2 - p0[k] for k in range(3))
        acc.poly([ring0[i], ring0[j], ring1[j], ring1[i]], mat, mid)


# ---- 3. evidence-based schedule ----------------------------------------------------------------
T = 0.40
ZTOP = 11.15            # wall top under the coping
COP0, COP1 = 11.15, 11.40   # LiDAR coping top 11.35-11.45
ROOF = 10.81            # LiDAR roof membrane 10.81-10.85
LOWZ = 3.10             # LiDAR low-zone top
WIN_W = 1.00
PITCH = 1.54            # P1 bay pitch inside a group
BASE_H = 0.62           # P1 pale base band (window sills sit inside it)

ROWS = {                # (z0, z1, depth) of the wall opening
    "dh_g": (0.20, 2.00, T), "dh_g_louvre": (0.20, 2.00, T),
    "door": (0.0, 2.05, T),
    "east_exit": (0.0, 2.08, T), "link1": (0.08, 2.28, T),
    "link2": (3.30, 5.50, T), "link3": (7.80, 10.00, T),
    "mechanical_link": (0.08, 2.28, T),             # r02: PS-SIGN head level with the window heads
    "blind": (3.70, 6.60, 0.10), "blind_s": (4.60, 6.60, 0.10),
    "dh_m": (3.85, 6.60, T),            # r02: SC-SV middle/top height ratio ~1.76; sill 3.85 keeps the glass above the 3.95 floor
    "dh_t": (8.40, 10.00, T),
}
DOOR_W = 1.10           # r02: PS-SIGN white surround ~1.15 m wide
PROJ_TOP, PROJ_COP, PROJ_ROOF = 10.85, 11.00, 10.90   # r02 LiDAR: projection edge max 10.98-11.00, inner roof 10.90-10.93

FACES = {
    "N": Face("N", "x", 12.71, +1, -19.65, 19.63),
    "E": Face("E", "y", 19.63, +1, -6.50, 12.71),
    "NotchN": Face("NotchN", "x", -6.50, -1, 3.74 - T, 19.63),
    "WingE": Face("WingE", "y", 3.74, +1, -12.71, -6.50 + T),
    "WingS": Face("WingS", "x", -12.71, -1, -3.50, 3.74),
    "WingW": Face("WingW", "y", -3.50, -1, -12.71, -6.50 + T),     # r02: runs on behind the projection (parapet above it)
    "ProjS": Face("ProjS", "x", -9.00, -1, -10.00, -3.50, z1=PROJ_TOP),
    "ProjW": Face("ProjW", "y", -10.00, -1, -9.00, -6.50, z1=PROJ_TOP),
    "MainS": Face("MainS", "x", -6.50, -1, -19.65, -3.50 + T),      # r02: LiDAR parapet line 11.2-11.3 behind the projection
    "W": Face("W", "y", -19.65, -1, -6.50, 12.71),
}
# ends that are concave corners were extended by T (inner faces close); convex ends get the coping overhang
CONCAVE = {"NotchN": (True, False), "WingE": (False, True), "WingW": (False, True), "ProjS": (False, False),
           "ProjW": (False, False), "MainS": (False, True)}   # r02: ProjS / ProjW end flush on the WingW / MainS faces
IN_LOW_ZONE = {"WingW", "ProjS", "ProjW", "MainS"}   # lower 3.1 m of these faces is inside the low enclosure
NO_BAND = {"WingS"}     # r02: party wall with the CL50 mass (LiDAR 11.0 continues south): plain brick, no base course
FACE_MAT = {"ProjS": "Peirce2 pale panel", "ProjW": "Peirce2 pale panel"}   # r02: aerial white band, no window marks
# base band ends (start, end extension): at convex corners the x-axis face runs 3 cm past the corner so the corner
# is closed; at concave corners the band stops at the other wall's outer face (r01: band ends buried in the walls
# left same-facing coincident faces)
BAND_EXT = {"N": (0.03, 0.03), "NotchN": (-T, 0.03), "WingE": (0.0, -(T + 0.03))}


def group(c, n=3, p=PITCH):
    return [round(c + (i - (n - 1) / 2) * p, 3) for i in range(n)]


SCHED = []      # (face, centre a, kind, source tag)
for gi, gc in enumerate((8.7, 3.2, -2.35)):                       # west: P1
    for b in group(gc):
        SCHED.append(("W", b, "dh_g_louvre" if abs(b - 7.16) < 0.05 else "dh_g", "P1"))
        SCHED.append(("W", b, "blind_s" if gi == 2 else "blind", "P1"))
        SCHED.append(("W", b, "dh_t", "P1"))
# Plan-registered ground openings and archive-photo / oblique upper schedule.
for i, bay in enumerate((-16.12, -14.64, -13.18)):
    SCHED.extend([("N", bay, "door" if i == 0 else "dh_g", "PS-SIGN; OEP-PLAN-2026"),
                  ("N", bay, "blind", "PS-SIGN"), ("N", bay, "dh_t", "PS-SIGN")])
for bay in (-9.46, -7.83, -6.22):
    SCHED.extend([("N", bay, "dh_g", "OEP-PLAN-2026"),
                  ("N", bay, "blind", "estimate above CAD bay"),
                  ("N", bay, "dh_t", "estimate above CAD bay")])
for bay in group(9.5) + group(15.3):
    SCHED.extend([("N", bay, kind, "SC-SV; EARCH-2621") for kind in ("dh_m", "dh_t")])
SCHED.extend(("N", -2.27, kind, "OEP-PLAN-2026; OEP-CONN-2026") for kind in ("link1", "link2", "link3"))
SCHED.append(("WingS", -2.27, "link1", "OEP-PLAN-2026; CL50-OEP"))
SCHED.append(("WingW", -9.15, "mechanical_link", "OEP-PLAN-2026"))
SCHED.append(("E", 8.705, "east_exit", "OEP-PLAN-2026; SC-SV"))
for centre in (8.7, 3.2, -2.35):
    SCHED.extend(("E", bay, kind, "SC-SV; ORTHO-2013; EARCH-2621")
                 for bay in group(centre) for kind in ("dh_m", "dh_t"))
for bays, middle in (((5.39, 6.93, 8.47, 10.01), "blind"), ((13.93, 15.47, 17.01), "dh_m")):
    SCHED.extend(("NotchN", bay, kind, "EARCH-2617/2618; ORTHO-2023")
                 for bay in bays for kind in (middle, "dh_t"))
SCHED.extend(("WingE", bay, kind, "ORTHO-2013") for bay in (-7.75, -9.30, -10.85) for kind in ("dh_m", "dh_t"))
SCHED.extend(("MainS", bay, kind, "EARCH-2617/2618; ORTHO-2023")
             for bay in (-16.44, -14.84, -13.23) for kind in ("blind", "dh_t"))

def _stable(s):
    h = 2166136261
    for ch in s:
        h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    return h


BLIND_LEVELS = [0.0, 0.0, 0.0, 0.18, 0.3, 0.45, 0.0, 0.62, 0.25, 0.85, 0.0, 0.38]


def blind_for(face_key, a, kind):
    return BLIND_LEVELS[_stable("%s|%.2f|%s" % (face_key, a, kind)) % len(BLIND_LEVELS)]


def exit_door(face, acc, opening):
    a0, a1, z0, z1 = (opening[key] for key in ("a0", "a1", "z0", "z1"))
    ground_exit = opening["kind"] == "east_exit"
    frame = "Peirce3 service door trim"
    for a in (a0, a1 - 0.045):
        face.lbox(acc, a, a + 0.045, z0, z1, 0.17, 0.34, frame)
    face.lbox(acc, a0 + 0.045, a1 - 0.045, z1 - 0.045, z1, 0.17, 0.34, frame)
    if ground_exit:
        face.lbox(acc, a0 + 0.045, a1 - 0.045, z0 + 0.013, z1 - 0.045, 0.24, 0.29, "Peirce2 door dark")
        face.lbox(acc, a0 + 0.12, a0 + 0.31, z0 + 0.94, z0 + 0.965, 0.222, 0.241, "Peirce2 metal grey")
    elif opening["kind"].startswith("link"):

        # Two recessed fire-door leaves at the enclosed PSYC connection.
        centre = (a0 + a1) / 2
        for u, v in ((a0 + 0.055, centre - 0.012), (centre + 0.012, a1 - 0.055)):
            face.lbox(acc, u, v, z0 + 0.016, z1 - 0.055, 0.20, 0.255, "Peirce2 metal grey")


openings = {k: [] for k in FACES}
for fk, a, kind, tag in SCHED:
    z0, z1, dep = ROWS[kind]
    w = {"door": DOOR_W, "east_exit": 0.91, "link1": 1.92, "link2": 1.92,
         "link3": 1.92, "mechanical_link": 1.50}.get(kind, WIN_W)
    openings[fk].append({"a0": a - w / 2, "a1": a + w / 2, "z0": z0, "z1": z1, "depth": dep,
                         "kind": kind, "a": a, "tag": tag})

coping = Acc("Peirce2 limestone coping (LiDAR top 11.40)")
base = Acc("Peirce2 pale base band (P1)")
for fk, face in FACES.items():
    wall = Acc("Peirce2 wall %s" % fk)
    face.wall(wall, openings[fk], mat=FACE_MAT.get(fk, "Peirce2 brick"))
    wall.build()
    win = Acc("Peirce2 openings %s" % fk)
    for o in openings[fk]:
        kind, a = o["kind"], o["a"]
        bl = blind_for(fk, a, kind)
        if kind in ("dh_g", "dh_g_louvre"):
            double_hung(face, win, a, WIN_W, o["z0"], o["z1"], upper=(3, 2), lower=(1, 1), blind=bl,
                        upper_louvre=(kind == "dh_g_louvre"))
        elif kind == "dh_t":
            double_hung(face, win, a, WIN_W, o["z0"], o["z1"], upper=(3, 2), lower=(3, 2), blind=bl)
        elif kind == "dh_m":
            double_hung(face, win, a, WIN_W, o["z0"], o["z1"], upper=(3, 3), lower=(3, 3), blind=bl)
        elif kind in ("blind", "blind_s"):
            blind_panel(face, win, a, WIN_W, o["z0"], o["z1"])
        elif kind == "door":
            door_with_louvre(face, win, a, DOOR_W, o["z1"])
        elif kind.startswith("link") or kind in ("east_exit", "mechanical_link"):
            exit_door(face, win, o)
    if win.f:
        win.build()
    if fk not in IN_LOW_ZONE and fk not in NO_BAND:
        cuts = sorted((o["a0"], o["a1"], o["z0"]) for o in openings[fk] if o["z0"] < BASE_H)
        ext0, ext1 = BAND_EXT.get(fk, (0.0, 0.0))
        s, e = face.a0 - ext0, face.a1 + ext1
        for c_a0, c_a1, c_z0 in cuts + [(e, e, 0.0)]:
            if c_a0 - s > 1e-4:
                face.lbox(base, s, c_a0, 0.0, BASE_H, -0.03, 0.0, "Peirce2 pale base")
            if c_a1 > c_a0 and c_z0 - 0.09 > 0.02:
                face.lbox(base, c_a0, c_a1, 0.0, c_z0 - 0.09, -0.03, 0.0, "Peirce2 pale base")  # under the sill
            s = max(s, c_a1)
base.build()

# ---- roof (inner outline, slab overlaps the walls by 2 cm) ----------------------------------------
OUTER = [(-19.65, 12.71), (19.63, 12.71), (19.63, -6.50), (3.74, -6.50), (3.74, -12.71), (-3.50, -12.71),
         (-3.50, -9.00), (-10.00, -9.00), (-10.00, -6.50), (-19.65, -6.50)]
INSET_SIGN = [(1, -1), (-1, -1), (-1, 1), (-1, 1), (-1, 1), (1, 1), (1, 1), (1, 1), (1, 1), (1, 1)]


def inset_outline(t, outer=OUTER, signs=INSET_SIGN):
    return [(x + sx * t, y + sy * t) for (x, y), (sx, sy) in zip(outer, signs)]


# r02: the projection (x -10..-3.5, y -9..-7) is a lower volume (LiDAR edge 11.0, roof 10.9) in the angle of the main
# south wall and the wing west wall, whose parapets (LiDAR 11.2-11.4) run on behind it: high coping on OUTER_MAIN
OUTER_MAIN = [(-19.65, 12.71), (19.63, 12.71), (19.63, -6.50), (3.74, -6.50), (3.74, -12.71), (-3.50, -12.71),
              (-3.50, -6.50), (-19.65, -6.50)]
INSET_MAIN = [(1, -1), (-1, -1), (-1, 1), (-1, 1), (-1, 1), (1, 1), (1, 1), (1, 1)]


def ring_slab(acc, outer, inner, z0, z1, mat):
    """Mitred ring between two parallel outlines: one closed solid, no overlapping boxes at the corners."""
    n = len(outer)
    area = sum(outer[i][0] * outer[(i + 1) % n][1] - outer[(i + 1) % n][0] * outer[i][1] for i in range(n))
    for i in range(n):
        j = (i + 1) % n
        o0, o1, i0, i1 = outer[i], outer[j], inner[i], inner[j]
        acc.poly([(o0[0], o0[1], z1), (o1[0], o1[1], z1), (i1[0], i1[1], z1), (i0[0], i0[1], z1)], mat, (0, 0, 1))
        acc.poly([(o0[0], o0[1], z0), (o1[0], o1[1], z0), (i1[0], i1[1], z0), (i0[0], i0[1], z0)], mat, (0, 0, -1))
        dx, dy = o1[0] - o0[0], o1[1] - o0[1]
        nout = (dy, -dx, 0.0) if area > 0 else (-dy, dx, 0.0)
        acc.poly([(o0[0], o0[1], z0), (o1[0], o1[1], z0), (o1[0], o1[1], z1), (o0[0], o0[1], z1)], mat, nout)
        acc.poly([(i0[0], i0[1], z0), (i1[0], i1[1], z0), (i1[0], i1[1], z1), (i0[0], i0[1], z1)], mat,
                 (-nout[0], -nout[1], 0.0))


# coping: one mitred ring 4 cm proud of the wall face, 4 cm past the inner wall face (r01 per-face boxes
# overlapped at the convex corners and rendered as black squares)
ring_slab(coping, inset_outline(-0.04, OUTER_MAIN, INSET_MAIN), inset_outline(T + 0.04, OUTER_MAIN, INSET_MAIN),
          COP0, COP1, "Peirce2 limestone")
coping_ob = coping.build()
cap_index = len(coping_ob.data.materials)
coping_ob.data.materials.append(MATS["Peirce3 dark cap flashing"])
for polygon in coping_ob.data.polygons:
    if polygon.center.y < -7.20:
        polygon.material_index = cap_index

pcop = Acc("Peirce2 projection low coping (LiDAR 11.0)")
pcop.box(-10.04, -3.50, -9.04, -8.56, PROJ_TOP, PROJ_COP, "Peirce3 dark cap flashing", skip=("+x",))
pcop.box(-10.04, -9.56, -8.56, -6.50, PROJ_TOP, PROJ_COP, "Peirce3 dark cap flashing", skip=("-y", "+y"))
pcop.build()

roof = Acc("Peirce2 roof slab and membrane (LiDAR 10.81)")
roof.ngon_slab(inset_outline(T - 0.02, OUTER_MAIN, INSET_MAIN), ROOF - 0.21, ROOF, "Peirce2 roof membrane",
               "Peirce2 ceiling")
roof.box(-10.00 + T - 0.02, -3.48, -9.00 + T - 0.02, -6.48, PROJ_ROOF - 0.21, PROJ_ROOF, "Peirce2 roof membrane")
roof.build()

units = Acc("Peirce2 roof units (LiDAR heights, 2018 and 2023 ortho positions)")
U = "Peirce2 unit light grey"
# r02b: the LiDAR cells sit ~0.5 m east of the GIS outline. The 2018 nadir and 2023 south-lean orthos, registered to the
# roof edges (cache r02_evidence/ortho2018, tools/ortho_overlay.py), put the north-west chain tops at x -14.45..-13.0,
# y ~3.1..9.8 (the dark patch north of it is its shadow): chain moved 0.45 m west, y kept. Heights stay LiDAR.
# r02b (RESEARCH ANSWER 9, dossier fdef89e3, ORTHO-2013 3-in leaf-off registered to the same coping edges): three
# contiguous curb units along x -14.45..-13.00: south box y 3.5..5.7, middle curb y 6.1..7.8, north mushroom
# exhaust hood y 8.4..9.9 (no duct run). LiDAR chain heights 11.9..12.84; the middle top (11.90) and the hood
# stem/cap split are estimates.
DXW = -0.45
CX0, CX1 = -14.45, -13.00
units.box(CX0 - 0.10, CX1 + 0.10, 8.3, 10.0, ROOF, ROOF + 0.15, "Peirce2 concrete")           # north curb
units.box(CX0, CX1, 8.4, 9.9, ROOF + 0.10, ROOF + 0.55, U)                                  # hood base
units.cyl(-13.725, 9.15, 0.45, ROOF + 0.50, 12.30, U)                                      # hood stem
units.cyl(-13.725, 9.15, 0.72, 12.30, 12.55, U)                                            # mushroom cap
units.cyl(-13.725, 9.15, 0.30, 12.50, 12.84, U)                                            # motor dome (LiDAR top)
units.box(CX0 - 0.10, CX1 + 0.10, 6.0, 7.9, ROOF, ROOF + 0.15, "Peirce2 concrete")            # middle curb
units.box(CX0, CX1, 6.1, 7.8, ROOF + 0.10, 11.90, U)                                        # middle unit
units.box(CX0, CX1, 3.6, 5.6, ROOF + 0.10, ROOF + 1.50, U)                                  # south unit
units.box(CX0 - 0.10, CX1 + 0.10, 3.5, 5.7, ROOF, ROOF + 0.15, "Peirce2 concrete")            # south curb
# north-east curb unit: orthos x ~3.4..4.7 (~1.2 x 1.6 m top), LiDAR top 11.55; ORTHO-2013 adds a lower white hood
# (~1.0 x 1.0 m) against its south face (y ~7.4..8.4) and a thin vent mast at its north-west corner (heights estimates)
units.box(3.4, 4.6, 8.4, 10.0, ROOF, 11.55, U)
units.box(3.32, 4.68, 8.32, 10.08, ROOF, ROOF + 0.12, "Peirce2 concrete")
units.box(3.5, 4.5, 7.4, 8.30, ROOF, 11.40, "Peirce2 window frame white")                  # low south hood
units.cyl(3.48, 9.92, 0.05, 11.50, 12.15, "Peirce2 window frame white")                    # vent mast
# exhaust fan ~1.4 m square (orthos), hood top 12.65 (LiDAR); its pipe runs on stands along x -10.9, over the
# main-south coping (2018 nadir, 2023 south-lean) and down that wall to the low roof (2023: faint line on the wall,
# 2018: relief line over the low roof; the drop is an estimate)
FX0, FY0 = -10.9, -2.8
units.box(FX0 - 0.7, FX0 + 0.7, FY0 - 0.7, FY0 + 0.7, ROOF, ROOF + 0.30, "Peirce2 concrete")
units.box(FX0 - 0.6, FX0 + 0.6, FY0 - 0.6, FY0 + 0.6, ROOF + 0.25, ROOF + 1.55, U)
units.cyl(FX0, FY0, 0.62, ROOF + 1.50, 12.65, U)
PZ0, PZ1 = 11.46, 11.58           # pipe clears the coping top (11.40)
units.box(FX0 - 0.06, FX0 + 0.06, -7.17, FY0 - 0.6, PZ0, PZ1, U)                        # run over the coping
units.box(FX0 - 0.06, FX0 + 0.06, -7.17, -7.05, LOWZ, PZ0, U)                           # drop down the wall
for yy in (-4.4, -5.6):
    units.box(FX0 - 0.08, FX0 + 0.08, yy - 0.08, yy + 0.08, ROOF, PZ0, "Peirce2 concrete")   # pipe stands
units.box(5.5, 6.1, -0.2, 0.4, ROOF, 11.60, "Peirce2 window frame white")   # small white vent (orthos; LiDAR cell 5.25)
units.build()

# ---- low zone: one-storey screened enclosure (LiDAR 3.1 m, 3.5 m at the south edge; P1 screen) -----
LOWPOLY = [(-19.65, -6.50), (-10.00, -6.50), (-10.00, -9.00), (-3.50, -9.00), (-3.50, -12.71), (-18.80, -12.71),
           (-18.80, -11.97), (-19.65, -11.97)]
low = Acc("Peirce2 low service enclosure (LiDAR 3.1 m)")
low.ngon_slab(LOWPOLY, LOWZ - 0.15, LOWZ, "Peirce2 roof membrane", "Peirce2 enclosure dark")

low.box(-19.72, -19.48, -11.52, -7.60, 2.80, LOWZ + 0.02, "Peirce2 metal grey")        # west fascia
# no two boxes share a same-facing face (coincident same-facing faces render black in Cycles: r01 coplanar check)
low.box(-19.72, -19.10, -7.60, -6.50, 0.0, LOWZ + 0.02, "Peirce2 pale base")           # pale pier (P1), 2 cm over the deck
low.box(-19.65, -19.05, -11.97, -11.52, 0.0, 3.38, "Peirce2 brick")                    # SW pier (under its coping)
low.box(-18.80, -18.45, -12.71, -11.97, 0.0, 3.38, "Peirce2 brick")                    # jog wall (under its coping)
low.box(-18.45, -3.50, -12.71, -12.41, 0.0, 3.38, "Peirce2 brick")                     # south wall (starts at the jog)
low.box(-18.84, -3.50, -12.75, -12.37, 3.38, 3.50, "Peirce2 limestone")                # its coping
low.box(-18.84, -18.41, -12.37, -12.01, 3.38, 3.50, "Peirce2 limestone")               # jog coping
low.box(-19.69, -18.41, -12.01, -11.48, 3.38, 3.50, "Peirce2 limestone")               # SW pier coping
low.build()

scr = Acc("Peirce2 low enclosure louvre screen (P1)")
lowW = Face("LowW", "y", -19.60, -1, -11.52, -7.60)
# P1: light-grey blades fill the opening up to the fascia. The blades overlap (rise > pitch) so the screen reads solid
# at eye level; a grey back plate stops the dark enclosure showing through from above (r01: open slats and a 0.28 m
# black band under the fascia read as dark stripes). The top rail is recessed from the post faces (no coincident faces).
louvre_strips(lowW, scr, -11.52, -7.60, 0.15, 2.76, pitch=0.10, depth=0.08, rise=0.12, d0=0.0)
lowW.lquad(scr, -11.52, -7.60, 0.15, 2.80, 0.11, "Peirce2 metal grey", True)
for a in (-11.52, -9.56, -7.60):
    lowW.lbox(scr, a - 0.05, a + 0.05, 0.0, 2.80, -0.02, 0.12, "Peirce2 metal grey")
lowW.lbox(scr, -11.52, -7.60, 2.74, 2.80, -0.005, 0.105, "Peirce2 metal grey")
lowW.lbox(scr, -11.52, -7.60, 0.0, 0.15, 0.0, 0.20, "Peirce2 concrete")
scr.build()

fence = Acc("Peirce2 black steel fence and gate (P1)")
FX = -19.72          # just in front of the screen (keeps the asset inside the GIS outline +10 cm)
for y in (-7.75, -9.60, -11.45):
    fence.box(FX - 0.035, FX + 0.035, y - 0.035, y + 0.035, 0.0, 1.50, "Peirce2 steel black")
for z in (0.12, 1.38):
    fence.box(FX - 0.02, FX + 0.02, -11.45, -7.75, z, z + 0.04, "Peirce2 steel black")
bar(fence, (FX, -9.65, 0.18), (FX, -11.40, 1.36), 0.018, "Peirce2 steel black")         # gate brace
bar(fence, (FX, -7.80, 0.18), (FX, -9.55, 1.36), 0.018, "Peirce2 steel black")
fence.build()

notch = Acc("Peirce2 notch low element (LiDAR 0.85-0.9 m)")
notch.box(5.8, 8.792, -9.5, -6.502, 0.0, 0.88, "Peirce2 concrete")
notch.box(8.808, 11.8, -9.5, -6.502, 0.0, 0.88, "Peirce2 concrete")
notch.build()
# Archived oblique shows regular flush joint lines in the windowless shaft cladding.
shaft = Acc("Peirce3 shaft cladding vertical joints")
for face_key in ("ProjS", "ProjW"):
    face = FACES[face_key]
    for a in range(1, round((face.a1 - face.a0) / 1.18)):
        pos = face.a0 + a * 1.18
        face.lbox(shaft, pos-.004, pos+.004, 3.115, 10.837, -.003, .001, "Peirce3 shaft panel joints")
shaft.build()

service = Acc("Peirce3 East exit rail and wall utilities")
E = FACES["E"]
# Rail at the lower service walk, observed in SC-SV and 2013 oblique.
for y in (8.23, 9.45, 10.61, 11.82):
    service.cyl(19.99, y, .027, 0.0, .96, "Peirce2 steel black", n=12)
for z in (.54, .94):
    bar(service, (19.99,8.23,z), (19.99,11.82,z), .023, "Peirce2 steel black")
principled("Peirce3 fire connection red", (.42,.031,.022), rough=.44)
E.lbox(service, 12.04, 12.30, .59, .85, -.077, 0.0, "Peirce3 fire connection red")
FACES["N"].lbox(service, 12.46, 12.68, .54, .72, -.019, .002, "Peirce2 door dark")
service.build()



# Interior: F1 partition centre lines digitized from the 2026 public OEP plan.
# Published upper-floor uses and photographed architectural features are retained;
# partition and stair details beyond the F1 plan are explicitly interpretive.
from mathutils import Vector

FLOORS = (0.08, 3.30, 7.80)
CEILINGS = (2.85, 6.95, 10.28)
WALL = "Peirce3 warm painted plaster"
BASEBOARD = "Peirce3 espresso vinyl cove"
FRAME = "Peirce3 brown hollow metal"
OAK = "Peirce3 honey oak"
STEEL = "Peirce3 brushed steel"
ACT = "Peirce3 acoustic tile"
VCT = "Peirce3 cream vinyl composition tile"
WAITFLOOR = "Peirce3 grey taupe vinyl"
CARPET = "Peirce3 warm loop carpet"
CLASSFLOOR = "Peirce3 classroom charcoal loop"
FROST = "Peirce3 frosted door vision panel"
LIGHT = "Peirce3 diffuser 4000 K"
INK = "Peirce3 room label ivory"
UPHOLSTERY = "Peirce3 blue-grey chair"
BOARD = "Peirce3 porcelain board"
FIRE = "Peirce3 red enamel"
PIPE = "Peirce3 painted pipe insulation"
TAUPE = "Peirce3 taupe vinyl cove"

for name, colour, roughness in (
    (WALL, (.57, .54, .48), .48), (BASEBOARD, (.024, .020, .018), .48),
    (FRAME, (.072, .039, .026), .46), (TAUPE, (.32, .27, .21), .48),
    (STEEL, (.38, .41, .42), .37), (INK, (.80, .79, .74), .55),
    (UPHOLSTERY, (.062, .091, .112), .77), (BOARD, (.82, .82, .78), .42),
    (FIRE, (.48, .018, .012), .42), (PIPE, (.53, .50, .43), .52)):
    principled(name, colour, rough=roughness)
surface_texture(OAK, (.36, .165, .049), .44, 7.0, .20, 100, .0018)
surface_texture(CARPET, (.32, .25, .19), .85, 2.4, .12, 160, .004)
surface_texture(CLASSFLOOR, (.117, .111, .105), .85, 4, .13, 160, .004)
_, _, frost = principled(FROST, (.65, .70, .67), rough=.42)
frost.inputs["Transmission Weight"].default_value = .30
_, _, diffuser = principled(LIGHT, (.83, .81, .76), rough=.45)
diffuser.inputs["Emission Color"].default_value = (.95, .92, .84, 1)
diffuser.inputs["Emission Strength"].default_value = 1.30


def tile_shader(name, colour, dim, mortar, roughness, variation):
    mat, nt, shader = surface_texture(name, colour, roughness, 29, variation, 180, .002)
    previous = shader.inputs["Base Color"].links[0].from_socket
    tile = nt.nodes.new("ShaderNodeTexBrick")
    tile.offset = 0
    tile.inputs["Scale"].default_value = 1
    tile.inputs["Brick Width"].default_value, tile.inputs["Row Height"].default_value = dim
    tile.inputs["Mortar Size"].default_value = mortar
    tile.inputs["Mortar Smooth"].default_value = .40
    tile.inputs["Color1"].default_value = (.88, .88, .88, 1)
    tile.inputs["Color2"].default_value = (1, 1, 1, 1)
    tile.inputs["Mortar"].default_value = (.53, .51, .49, 1)
    nt.links.new(nt.nodes.new("ShaderNodeTexCoord").outputs["Object"], tile.inputs["Vector"])
    multiply = nt.nodes.new("ShaderNodeVectorMath")
    multiply.operation = "MULTIPLY"
    nt.links.new(previous, multiply.inputs[0])
    nt.links.new(tile.outputs["Color"], multiply.inputs[1])
    nt.links.new(multiply.outputs["Vector"], shader.inputs["Base Color"])


tile_shader(ACT, (.66, .64, .59), (1.22, .61), .008, .90, .11)
tile_shader(VCT, (.39, .33, .26), (.305, .305), .0014, .32, .18)
tile_shader(WAITFLOOR, (.27, .23, .19), (.305, .305), .0015, .33, .25)

level_collections = []
for level, basis in enumerate(("2026 public CAD", "documented program / inferred plan", "documented program / inferred plan"), 1):
    collection = bpy.data.collections.new(f"F{level} | {basis}")
    collection["source_basis"] = basis
    interior_coll.children.link(collection)
    level_collections.append(collection)

# Rectangle decomposition avoids coincident floor faces and cuts actual structural core openings.
PLAN_RECTS = [(-19.27, 3.36, -6.12, 12.33), (3.36, 19.25, -6.12, 12.33), (-3.12, 3.36, -12.33, -6.12)]
GROUND_RECTS = PLAN_RECTS + [(-19.27, -3.12, -11.96, -6.12), (-18.42, -3.12, -12.33, -11.96)]
CORE_VOID = (-1.15, 1.70, 7.55, 12.12)
LIFT_VOID = (.30, 1.69, 7.05, 7.55)
STAIR_SOUTH = (-3.11, -1.49, -12.23, -8.84)
WAIT_AREA = (8.53, 11.0, -.44, 6.68)
CLASS_AREA = (4.65, 19.23, 6.76, 12.30)


def sheet(acc, rects, holes, z0, z1, material):
    xcuts = sorted(set(x for a, b, c, d in rects + holes for x in (a, b)))
    ycuts = sorted(set(y for a, b, c, d in rects + holes for y in (c, d)))
    for u, v in zip(xcuts, xcuts[1:]):
        for s, t in zip(ycuts, ycuts[1:]):
            x, y = (u + v) / 2, (s + t) / 2
            if any(a < x < b and c < y < d for a, b, c, d in rects) and not any(
                    a < x < b and c < y < d for a, b, c, d in holes):
                acc.box(u, v, s, t, z0, z1, material)


for idx, collection in enumerate(level_collections):
    floor, ceiling = FLOORS[idx], CEILINGS[idx]
    slab = Acc(f"F{idx + 1} structural floor")
    core_holes = [CORE_VOID, LIFT_VOID, STAIR_SOUTH] if idx else []
    sheet(slab, GROUND_RECTS if idx == 0 else PLAN_RECTS, core_holes,
          0.0 if idx == 0 else floor - .25, floor - .012, "Peirce2 concrete")
    slab.build(collection)
    finish = Acc(f"F{idx + 1} finished floor")
    regions = (GROUND_RECTS, PLAN_RECTS, PLAN_RECTS)[idx]
    patch = ([WAIT_AREA], [CLASS_AREA], [])[idx]
    sheet(finish, regions, core_holes + patch, floor - .012, floor, (VCT, VCT, CARPET)[idx])
    if patch:
        sheet(finish, patch, [], floor - .012, floor, (WAITFLOOR, CLASSFLOOR)[idx])
    finish.build(collection)
    soffit = Acc(f"F{idx + 1} 2x4 suspended acoustic ceiling")
    # F3 caps the final stair landing, while the lower ceilings stop at the stair enclosure.
    sheet(soffit, regions, [CORE_VOID, LIFT_VOID, STAIR_SOUTH] if idx < 2 else [], ceiling, ceiling + .075, ACT)
    soffit.build(collection)


def wall(acc, axis, origin, a0, a1, floor, ceiling, doors=(), width=.13, base=BASEBOARD):
    def piece(u, v, z0, z1, material, depth, offset=0):
        if axis == "x":
            acc.box(u, v, origin + offset - depth / 2, origin + offset + depth / 2, z0, z1, material)
        else:
            acc.box(origin + offset - depth / 2, origin + offset + depth / 2, u, v, z0, z1, material)

    spans = []
    cursor = a0
    for lo, hi, style in sorted(doors):
        spans.append((cursor, lo))
        head = floor + 2.12
        piece(lo, hi, head, ceiling, WALL, width)
        for u, v in ((lo, lo + .042), (hi - .042, hi)):
            piece(u, v, floor, head, FRAME if style != "cased" else WALL, width + .045)
        piece(lo + .042, hi - .042, head - .043, head, FRAME if style != "cased" else WALL, width + .045)
        if style == "oak":
            piece(lo + .05, hi - .05, floor + .012, head - .049, OAK, .047)
            piece(hi - .22, hi - .11, floor + 1.02, floor + 1.047, STEEL, .069)
        elif style == "glazed":
            for u, v in ((lo + .05, lo + .21), (hi - .21, hi - .05)):
                piece(u, v, floor + .013, head - .05, OAK, .044)
            piece(lo + .21, hi - .21, floor + .013, floor + .29, OAK, .044)
            piece(lo + .21, hi - .21, head - .25, head - .05, OAK, .044)
            piece(lo + .21, hi - .21, floor + .29, head - .25, FROST, .027)
        elif style == "elevator":
            mid = (lo + hi) / 2
            piece(lo + .05, mid - .005, floor + .009, head - .05, STEEL, .039)
            piece(mid + .005, hi - .05, floor + .009, head - .05, STEEL, .039)
        cursor = hi
    spans.append((cursor, a1))
    for u, v in spans:
        if v <= u:
            continue
        piece(u, v, floor, ceiling, WALL, width)
        for offset in (-width / 2 - .004, width / 2 + .004):
            piece(u, v, floor + .001, floor + .103, base, .012, offset)


# Raster control points on the registered research image:
# X=0 at px 913, Y=0 at py 626, approximately 33.3 px per metre in both axes.
x_m = lambda p: (p - 913) / 33.30
y_m = lambda p: (626 - p) / 33.30
ground = Acc("F1 CAD partitions and door casings")
ground_horizontal = [
    (369, 274, 801, [(411, 443, "oak"), (479, 509, "oak"), (509, 541, "oak"), (643, 675, "oak"), (683, 716, "oak")]),
    (430, 274, 801, [(353, 385, "oak"), (487, 520, "open")]),
    (551, 274, 391, [(305, 357, "open")]),
    (626, 274, 479, [(299, 333, "oak")]),
    (612, 391, 479, []),
    (694, 391, 626, [(478, 513, "open")]),
    (742, 479, 800, [(548, 578, "oak"), (587, 619, "oak"), (693, 726, "oak")]),
    (833, 275, 786, []),
    (519, 522, 626, []), (610, 522, 626, []), (532, 626, 799, []),
    (633, 626, 799, []), (695, 626, 800, [(633, 663, "oak"), (767, 796, "oak")]),
    (436, 800, 877, []), (342, 968, 1438, [(978, 1011, "open"), (1253, 1286, "oak")]),
    (310, 1437, 1552, [(1450, 1485, "oak")]),
    (383, 1437, 1552, []), (474, 1437, 1552, []), (567, 1437, 1552, []), (658, 1437, 1552, []),
    (399, 925, 1382, [(979, 1010, "oak"), (1067, 1099, "oak"),
                      (1107, 1139, "oak"), (1196, 1228, "open"), (1306, 1337, "oak")]),
    (523, 925, 1382, [(1221, 1254, "open")]),
    (647, 925, 1382, [(978, 1010, "oak"), (1067, 1098, "oak"), (1107, 1137, "oak"),
                      (1196, 1228, "cased"), (1306, 1337, "oak")]),
    (702, 863, 1437, [(975, 1008, "oak"), (1017, 1049, "oak"), (1100, 1134, "oak"),
                      (1232, 1264, "oak"), (1273, 1305, "oak"), (1354, 1387, "oak")]),
    (827, 930, 1024, []), (945, 864, 1023, []),
]
ground_vertical = [
    (449, 219, 369, []), (571, 219, 369, []), (680, 219, 369, []),
    (799, 219, 828, [(434, 470, "open"), (530, 550, "oak"), (621, 634, "open"),
                     (662, 691, "oak"), (704, 738, "open")]),
    (354, 369, 430, [(382, 412, "oak")]), (479, 369, 828, [(374, 412, "open"), (513, 547, "oak"), (613, 646, "oak")]),
    (391, 548, 828, []), (523, 430, 695, [(486, 518, "oak"), (562, 593, "oak"), (657, 691, "oak")]),
    (625, 430, 695, []), (666, 633, 695, []), (731, 633, 666, []),
    (583, 742, 827, []), (689, 742, 827, []),
    (873, 218, 437, []), (970, 219, 350, []), (1067, 219, 342, []),
    (1204, 219, 342, [(260, 293, "oak")]),
    (1436, 219, 310, []), (1436, 382, 828, [(388, 418, "oak"), (480, 511, "oak"),
                                           (572, 603, "oak"), (663, 695, "oak")]),
    (924, 399, 647, []), (1011, 399, 647, []), (1103, 399, 647, []),
    (1196, 399, 647, []), (1286, 399, 647, []), (1382, 399, 647, []),
    (929, 702, 830, []), (1013, 702, 830, []), (1099, 702, 830, []),
    (1183, 702, 830, []), (1269, 702, 830, []), (1354, 702, 830, []),
    (864, 702, 1027, [(895, 929, "oak"), (948, 978, "oak")]),
    (940, 829, 945, [(899, 929, "oak")]),
    (786, 834, 1025, [(901, 952, "open")]),
]
for py, left, right, doors in ground_horizontal:
    wall(ground, "x", y_m(py), max(-19.27, x_m(left)), min(19.25, x_m(right)), .08, 2.85,
         [(x_m(a), x_m(b), style) for a, b, style in doors])
for px, top, bottom, doors in ground_vertical:
    wall(ground, "y", x_m(px), max(-12.33, y_m(bottom)), min(12.33, y_m(top)), .08, 2.85,
         [(y_m(b), y_m(a), style) for a, b, style in doors])
ground.build(level_collections[0])


def door_at(a, width=.94, style="oak"):
    return (a - width / 2, a + width / 2, style)


for idx in (1, 2):
    floor, ceiling = FLOORS[idx], CEILINGS[idx]
    base = TAUPE if idx == 2 else BASEBOARD
    acc = Acc(f"F{idx+1} wall and room group layout")
    west_edges = [-19.27, -14.35, -9.70, -4.66]
    # West wall divisions sit on brick piers between groups and avoid exterior sashes.
    wall(acc, "x", 5.92, -19.27, -3.41, floor, ceiling, [door_at(-17.3), door_at(-11.3), door_at(-6.1)], base=base)
    wall(acc, "x", .42, -19.27, -3.41, floor, ceiling, [door_at(-17.3), door_at(-11.3), door_at(-6.1)], base=base)
    wall(acc, "x", -2.00, -14.35, -3.41, floor, ceiling, [door_at(-11), door_at(-6.22)], base=base)
    for x in west_edges[1:]:
        for y0, y1 in ((5.92, 12.32), (.42, 5.92), (-6.47, -2.00)):
            wall(acc, "y", x, y0, y1, floor, ceiling, base=base)
    wall(acc, "y", -3.41, -12.3 if idx == 1 else -8.76, 12.32, floor, ceiling,
         [door_at(-3.4), door_at(4.0), door_at(7.0)] if idx == 1 else [door_at(-3.4), door_at(4.0), door_at(7.0)], base=base)
    wall(acc, "y", 4.65, 6.76, 12.32, floor, ceiling, base=base)
    wall(acc, "x", 6.76, 4.65, 19.24, floor, ceiling, [door_at(5.40, style="open"), door_at(17.35)], base=base)
    if idx == 2:
        wall(acc, "y", 12.37, 6.76, 12.32, floor, ceiling, base=base)
    wall(acc, "y", 14.85, -2.0, 6.76, floor, ceiling,
         [door_at(1.70), door_at(5.47)], base=base)
    wall(acc, "x", .42, 14.85, 19.24, floor, ceiling, base=base)
    wall(acc, "x", -2.0, .25, 14.85, floor, ceiling,
         [door_at(2.45), door_at(5.90), door_at(10.53), door_at(13.72)], base=base)
    for x in (4.46, 7.68, 12.0, 15.0):
        wall(acc, "y", x, -6.09, -2.0, floor, ceiling, base=base)
    wall(acc, "y", .25, -2.0, 5.80, floor, ceiling, [door_at(.2)], base=base)
    wall(acc, "x", 5.80, .25, 14.85, floor, ceiling,
         [door_at(1.99, 1.02, "glazed" if idx == 2 else "open"), door_at(10.15), door_at(13.33)], base=base)
    for x in (7.80, 11.65):
        wall(acc, "y", x, -2.0, 5.80, floor, ceiling, base=base)
    if idx == 2:
        wall(acc, "x", 1.20, 1.46, 7.80, floor, ceiling, base=base)
        wall(acc, "y", 1.46, 1.20, 5.80, floor, ceiling, base=base)
    wall(acc, "x", -6.43, -1.48, 3.35, floor, ceiling, [door_at(-.05)], base=base)
    wall(acc, "y", -1.48, -12.30, -6.43, floor, ceiling, [door_at(-8.10, style="open")], base=base)
    acc.build(level_collections[idx])


def area_light(name, collection, location, watts, size, colour=(1, .92, .80)):
    data = bpy.data.lights.new(name, "AREA")
    data.energy, data.shape, data.size, data.color = watts, "DISK", size, colour
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    obj.parent, obj.location = root, location
    obj.rotation_euler = (0, 0, 0)


def luminaire(acc, x, y, z, long_axis="x", strip=False):
    dx, dy = (1.20, .17 if strip else .39) if long_axis == "x" else (.17 if strip else .39, 1.20)
    acc.box(x - dx / 2, x + dx / 2, y - dy / 2, y + dy / 2, z - .053, z, STEEL)
    acc.box(x - dx / 2 + .025, x + dx / 2 - .025, y - dy / 2 + .017, y + dy / 2 - .017,
            z - .068, z - .044, LIGHT)


for idx in range(3):
    collection = level_collections[idx]
    z = CEILINGS[idx]
    acc = Acc(f"F{idx+1} luminaires and corridor fixtures")
    points = [(-2.4, y) for y in (-10.5, -6.5, -2.4, 1.5, 5.1, 9.6)]
    points += [(x, 7.73 if idx == 0 else 6.23) for x in (3.2, 7.7, 12.2, 16.8)]
    points += [(14.73 if idx == 0 else 13.8, y) for y in (0.45, 3.4)]
    points += [(x, -1.47) for x in (3.7, 8.0, 12.1)]
    points += [(x, y) for x in (-16.4, -11.5, -6.9) for y in (-4.2, 2.4, 9.5)]
    points += [(17.2, y) for y in (-3.9, 2.8, 9.6)]
    for x, y in points:
        luminaire(acc, x, y, z, long_axis="y" if x < 0 else "x", strip=idx == 0)
        area_light(f"F{idx+1} ceiling pool", collection, (x, y, z - .08), 21 if idx != 1 else 38, .76)
    acc.build(collection)


def stair(acc, bounds, z_start, z_finish, count, two_flights=True):
    x0, x1, y0, y1 = bounds
    half = (x1 - x0) / 2
    y_turn = y1 - .78
    mats = ("Peirce2 concrete", FRAME)
    rise = (z_finish - z_start) / count
    n_first = count // 2 if two_flights else count
    n_last = count - n_first
    for flight, steps, offset in ((0, n_first, 0), (1, n_last, n_first)):
        if not steps:
            continue
        left = x0 + .05 + flight * half
        right = x1 - .05 if not two_flights else left + half - .10
        run = (y_turn - y0) / steps
        for n in range(steps):
            local = n if flight == 0 else steps - n - 1
            front = y0 + local * run
            top = z_start + (n + offset + 1) * rise
            acc.box(left, right, front, front + run, top - .20, top, mats[0])
            nosing = front + .014 if flight == 0 else front + run - .014
            acc.box(left + .02, right - .02, nosing - .011, nosing + .011, top, top + .005, mats[1])
            if n % 3 == 0 or n == steps - 1:
                y = front + run / 2
                rail_x = right - .08 if flight == 0 else left + .08
                acc.cyl(rail_x, y, .016, top, top + .88, mats[1], n=10)
        rail_x = right - .08 if flight == 0 else left + .08
        first, last = (y0 + .06, y_turn - .06) if flight == 0 else (y_turn - .06, y0 + .06)
        bar(acc, (rail_x, first, z_start + (offset + 1) * rise + .88),
            (rail_x, last, z_start + (offset + steps) * rise + .88), .024, mats[1])
    landing_top = z_start + n_first * rise
    acc.box(x0 + .03, x1 - .03, y_turn, y1, landing_top - .22, landing_top, mats[0])
    acc.box(x0 + half + .01, x1 - .03, y0 - min(.35, y0 + 12.32), y0, z_finish - .18, z_finish, mats[0])


for idx in range(3):
    floor, ceil = FLOORS[idx], CEILINGS[idx]
    core = Acc(f"F{idx+1} central stair enclosure and elevator 169")
    wall(core, "y", -1.17, 7.55, 12.30, floor, ceil, [door_at(8.15, style="open")])
    wall(core, "y", 1.73, 7.10, 12.30, floor, ceil)
    wall(core, "x", 7.08, .24, 1.73, floor, ceil, [door_at(1.00, 1.08, "elevator")])
    wall(core, "y", .23, 7.10, 7.54, floor, ceil)
    if idx != 2:
        stair(core, CORE_VOID, floor, FLOORS[idx + 1], (18, 24)[idx])
        stair(core, STAIR_SOUTH, floor, FLOORS[idx + 1], (18, 24)[idx])
    core.build(level_collections[idx])
    area_light("Stair landing ceiling pool", level_collections[idx], (.10, 10.54, ceil - .09), 42, .95)


def chair(acc, x, y, z, oak=False, backs="north"):
    wood = OAK if oak else FRAME
    seat = OAK if oak else UPHOLSTERY
    acc.box(x-.225, x+.225, y-.21, y+.19, z+.422, z+.463, seat)
    line = y+.16 if backs == "north" else y-.16
    for u in (x-.178, x+.178):
        for v in (y-.155, y+.155):
            acc.box(u-.018, u+.018, v-.018, v+.018, z+.003, z+.435, wood)
        acc.box(u-.023, u+.023, line-.020, line+.020, z+.443, z+.89, wood)
    for a, b in ((.56, .608), (.662, .712), (.77, .87)) if oak else ((.64, .88),):
        acc.box(x-.181, x+.181, line-.022, line+.022, z+a, z+b, seat)


def table(acc, x, y, z, w, d, top=OAK):
    acc.box(x-w/2, x+w/2, y-d/2, y+d/2, z+.719, z+.754, top)
    for px in (x-w/2+.08, x+w/2-.08):
        for py in (y-d/2+.075, y+d/2-.075):
            acc.box(px-.023, px+.023, py-.023, py+.023, z, z+.720, FRAME)


def label(collection, text, position, size):
    data = bpy.data.curves.new(text, "FONT")
    data.body, data.align_x, data.size = text, "CENTER", size
    data.materials.append(MATS[INK])
    obj = bpy.data.objects.new(text, data)
    collection.objects.link(obj)
    obj.parent, obj.location = root, position
    obj.rotation_euler = (math.pi / 2, 0, 0)


wait = Acc("PRCE 171 | waiting room photographed furnishings")
for y in (1.18, 1.73, 2.28):
    # The reference's right-side ladderback seating is rotated toward the room.
    x, z = 10.79, FLOORS[0]
    wait.box(x-.21, x+.18, y-.224, y+.224, z+.422, z+.465, OAK)
    for u in (x-.17, x+.145):
        for v in (y-.178, y+.178):
            wait.box(u-.019, u+.019, v-.020, v+.020, z, z+.44, OAK)
    for v in (y-.178, y+.178):
        wait.box(x+.125, x+.169, v-.023, v+.023, z+.45, z+.89, OAK)
    for a, b in ((.57,.62),(.68,.73),(.78,.88)):
        wait.box(x+.124, x+.172, y-.183, y+.183, z+a, z+b, OAK)
def pipe_path(acc, points, radius, material):
    rings = []
    for i, point in enumerate(points):
        previous = Vector(points[max(0, i - 1)])
        following = Vector(points[min(len(points) - 1, i + 1)])
        tangent = (following - previous).normalized()
        axis = tangent.cross(Vector((1, 0, 0))).normalized()
        second = tangent.cross(axis)
        origin = Vector(point)
        ring = [origin + radius * (math.cos(2*math.pi*j/20)*axis + math.sin(2*math.pi*j/20)*second)
                for j in range(20)]
        if rings:
            prior, base = rings[-1]
            for j in range(20):
                k = (j + 1) % 20
                normal = tuple((ring[j] + ring[k]) / 2 - origin)
                acc.poly([prior[j], prior[k], ring[k], ring[j]], material, normal)
        rings.append((ring, origin))
    acc.poly(rings[0][0], material, tuple(Vector(points[0])-Vector(points[1])))
    acc.poly(rings[-1][0], material, tuple(Vector(points[-1])-Vector(points[-2])))


for x, radius in ((8.85, .099), (9.22, .071)):
    elbow = [(x, .35 - .25*math.sin(a), 2.40 + .25*math.cos(a))
             for a in (0, .26, .52, .79, 1.05, 1.31, math.pi/2)]
    pipe_path(wait, [(x,5.95,2.65), (x,.52,2.65)] + elbow + [(x,.10,2.32)], radius, PIPE)
    for y in (.47, 2.15, 4.19):
        pipe_path(wait, [(x,y,2.65), (x,y+.10,2.65)], radius+.024, PIPE)
pipe_path(wait, [(9.47,.65,2.77), (10.95,2.83,2.77)], .027, FRAME)
pipe_path(wait, [(10.18,1.70,2.80), (10.18,1.70,2.69)], .037, FIRE)
for r, z in ((.24, 2.801), (.196, 2.784), (.153, 2.77), (.108, 2.757)):
    wait.cyl(10.35, 3.40, r, z, z+.017, STEEL, n=32)
luminaire(wait, 9.74, 2.7, 2.845, strip=True)
luminaire(wait, 9.74, 5.25, 2.845, strip=True)
wait.box(9.03, 9.36, -.662, -.642, 2.298, 2.428, FRAME)
wait.build(level_collections[0])
label(level_collections[0], "171", (9.20, -.665, 2.323), .09)
for y in (2.5, 5.1):
    area_light("171 strip lighting", level_collections[0], (9.67, y, 2.73), 48, .75)


classroom = Acc("PRCE 277 | 55 tablet-arm seats and teaching equipment")
z = FLOORS[1]
# Five banks of eleven seats with a centre aisle; furnishing grid and exact room envelope are estimates.
for r in range(5):
    for c in range(11):
        x = 5.35 + c * .97 + (1.04 if c >= 5 else 0)
        y = 7.60 + r * .83
        chair(classroom, x, y, z, backs="north")
        classroom.box(x+.11, x+.15, y-.14, y-.09, z+.44, z+.725, FRAME)
        classroom.box(x-.08, x+.235, y-.30, y-.005, z+.704, z+.741, OAK)
table(classroom, 16.30, 7.20, z, 1.22, .44)
classroom.box(16.07, 16.48, 7.10, 7.16, z+.77, z+1.07, UPHOLSTERY)
classroom.box(8.16, 13.20, 6.834, 6.880, z+.89, z+2.34, STEEL)
classroom.box(8.22, 13.14, 6.881, 6.899, z+.94, z+2.285, BOARD)
for y in (8.20, 10.65):
    for x in (6.85, 10.70, 15.28):
        luminaire(classroom, x, y, 6.95)
        area_light("PRCE 277 troffer", level_collections[1], (x,y,6.85), 79, .95)
classroom.build(level_collections[1])


fit = Acc("PRCE 250 | F2 departmental electronics benches")
for y in (-11.4, -9.7, -8.0):
    table(fit, 2.53, y, FLOORS[1], 1.21, .81, CLASSFLOOR)
    chair(fit, 1.56, y, FLOORS[1])
fit.build(level_collections[1])
fit = Acc("F3 copy centre, offices and break lounge")
for x, y in ((-17.7,8.7),(-11.5,8.7),(-6.6,8.7),(-17.4,3.5),(-11.4,3.5),(-6.4,3.5),
             (-17.4,-4.4),(-11.5,-4.4),(-6,-4.5),(16.7,-4.35),(17.7,3.8),(16.5,9.4),
             (9.8,-4.3),(5.6,-4.3)):
    table(fit,x,y,FLOORS[2],1.23,.62)
    chair(fit,x,y-.54,FLOORS[2], backs="south")
    fit.box(x-.21,x+.23,y+.11,y+.16,8.57,8.85,UPHOLSTERY)
for x, y in ((13.85,-4.40),(14.05,-3.62)):
    fit.box(x-.31,x+.32,y-.28,y+.28,7.8,8.51,STEEL)
    fit.box(x-.34,x+.34,y-.29,y+.29,8.56,8.72,BOARD)
    fit.box(x-.25,x+.26,y-.29,y+.17,8.74,8.79,FRAME)
fit.box(6.82,7.24,5.526,5.727,9.42,9.62,FIRE)
fit.box(6.88,7.18,5.511,5.528,9.47,9.54,BOARD)
for x in (2.95,5.95):
    luminaire(fit,x,3.54,10.28)
    area_light("F3 break lounge troffer",level_collections[2],(x,3.54,10.20),92,1.23)
fit.build(level_collections[2])


def mural_wall(name, y, x0, x1, north, palette):
    """Original flat geometric mural placeholder, set to the photographed opposing-wall arrangement."""
    acc = Acc(name)
    outward = 1 if not north else -1
    span = x1 - x0
    for idx, colour in enumerate(palette):
        principled(f"{name} pigment {idx}", colour, rough=.74)
    def paint(points, layer, colour):
        depth = y + outward * layer * .001
        acc.poly([(x0 + u * span, depth, 7.90 + v * 2.34) for u,v in points],
                 f"{name} pigment {colour}", (0, outward, 0))
    paint([(0,0), (1,0), (1,1), (0,1)], 0, 0)
    paint([(0,0),(.38,0),(.67,.34),(.39,.47),(.53,1),(.29,1),(.16,.62),(0,.47)], 1,1)
    paint([(.65,0),(1,0),(1,.86),(.82,.74),(.59,.34),(.40,.26)], 2,2)
    for layer,(cx,cz,rx,rz,colour) in enumerate(((.52,.58,.16,.30,3),(.72,.37,.055,.11,4),(.30,.32,.065,.15,4)),3):
        paint([(cx+rx*math.cos(2*math.pi*i/32),cz+rz*math.sin(2*math.pi*i/32)) for i in range(32)],layer,colour)
    for ix in (1, 2, 3, 4):
        x = x0 + ix * span / 5
        acc.box(x-.004,x+.004,y+outward*.007,y+outward*.010,7.91,10.22,f"{name} pigment 0")
    acc.build(level_collections[2])


mural_wall("Lounge south wall abstract mural", 1.271, 1.535, 7.723, False,
           ((.090,.031,.10),(.46,.032,.27),(.09,.31,.12),(.26,.105,.061),(.71,.32,.055)))
mural_wall("Lounge north wall abstract mural", 5.727, 2.575, 7.723, True,
           ((.084,.036,.025),(.60,.025,.024),(.83,.49,.029),(.31,.12,.069),(.82,.76,.65)))


def world_bbox(obj):
    points = [obj.matrix_world @ Vector(p) for p in obj.bound_box]
    return tuple(f(v[axis] for v in points) for axis in range(3) for f in (min, max))


bpy.context.view_layer.update()
REPORT_DATA["interior_levels"] = [
    {"floor": n, "floor_top_m": z, "ceiling_m": ceil, "basis": collection["source_basis"]}
    for n, (z,ceil,collection) in enumerate(zip(FLOORS,CEILINGS,level_collections),1)]
REPORT_DATA["classroom_277_seats"] = 55
REPORT_DATA["ground_cad_partitions"] = len(ground_horizontal) + len(ground_vertical)
REPORT_DATA["interior_layout_assumptions"] = [
    "Upper room boundaries, partition and furnishings inferred where unpublished",
    "PRCE 171 photographic layout reconstructed in interior core; location approximate",
    "Opposing mural surfaces depict original abstract placeholders",
    "The first floor is grade-shifted to 0.08 m above local asset zero",
    "South upper-floor stair configuration is interpretive",
]

# ---- 5. portability, save, report ---------------------------------------------------------------
for sc in bpy.data.scenes:
    if sc.render.filepath != "//":
        REPORT_DATA["notes"].append("scene %s render.filepath %r -> '//'" % (sc.name, sc.render.filepath))
        sc.render.filepath = "//"

ext_imgs = []
for img in bpy.data.images:
    if img.source in ("FILE", "SEQUENCE", "MOVIE") and img.packed_file is None and img.filepath:
        ext_imgs.append((img.name, img.filepath))
REPORT_DATA["external_images_before_purge"] = ext_imgs

try:
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
except Exception as exc:
    REPORT_DATA["notes"].append("orphans_purge failed: %r" % (exc,))

no_mat = [o.name for o in coll_objects_recursive(coll)
          if o.type == "MESH" and (len(o.data.materials) == 0 or all(m is None for m in o.data.materials))]
REPORT_DATA["mesh_objects_without_material"] = no_mat

xs, ys, zs = [], [], []
for o in coll.objects:
    if o.name.startswith("Peirce2") and o.type == "MESH":
        bb = world_bbox(o)
        xs += [bb[0], bb[1]]; ys += [bb[2], bb[3]]; zs += [bb[4], bb[5]]
REPORT_DATA["exterior_bbox"] = [round(min(xs), 3), round(max(xs), 3), round(min(ys), 3), round(max(ys), 3),
                                round(min(zs), 3), round(max(zs), 3)]
REPORT_DATA["root_matrix_identity"] = all(abs(root.matrix_world[i][j] - (1.0 if i == j else 0.0)) < 1e-6
                                          for i in range(4) for j in range(4))
REPORT_DATA["counts"] = {"objects_total": len(coll_objects_recursive(coll)),
                         "interior_objects": len(interior_coll.all_objects),
                         "interior_hidden": len(REPORT_DATA["interior_hidden"]),
                         "exterior_objects": len(coll.objects) - 1,
                         "openings": {k: len(v) for k, v in openings.items()}}
REPORT_DATA["schedule"] = [{"face": f, "a": a, "kind": k, "source": t} for f, a, k, t in SCHED]

os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
REPORT_DATA["out"] = OUT
REPORT_DATA["out_sha256"] = sha256(OUT)
REPORT_DATA["out_bytes"] = os.path.getsize(OUT)
os.makedirs(os.path.dirname(REPORT), exist_ok=True)
with open(REPORT, "w", encoding="utf-8") as f:
    json.dump(REPORT_DATA, f, indent=1)
print("PEIRCE2_BUILD_OK", OUT, REPORT_DATA["out_sha256"], REPORT_DATA["counts"])
