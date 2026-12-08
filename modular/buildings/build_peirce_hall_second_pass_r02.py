"""Peirce Hall (peirce_hall) second-pass exterior builder (Rossen, exterior-only mode, brief 1.6).

Run only through the wrapper:
  python audit/second_pass_rossen_next30/tools/run_blender.py --building peirce_hall -- \
      --python modular/buildings/build_peirce_hall_second_pass.py -- \
      <ABS base_blend> <expected_base_sha256> <ABS out_blend> <ABS report_json>

What it does:
  1. opens the exact first-pass base copy (sha256 verified),
  2. deletes the first-pass exterior objects (keeps AssetRoot_peirce_hall, the Interior_Interpretive
     sub-collection and the direct "Interpretive ..." objects = the interior, out of scope),
  3. builds a new exterior from the evidence in research/second_pass/buildings/peirce_hall/
     (second_pass_findings.md): GIS outline, LiDAR heights, P1 / PS-SIGN / SC-SV bay schedules,
  4. fixes interior items that would show outside the new walls (floor plates reshaped to the new
     inner outline, third-floor mural moved out of the notch wall, objects outside the new walls hidden),
  5. resets scene.render.filepath to '//', saves compressed, writes a JSON report.
All new objects are named "Peirce2 ..." and parented to AssetRoot_peirce_hall (identity).
Local frame: X east, Y north, Z up, metres.

r02 (review_r01 findings 1-8): north-east middle row glazed (SC-SV); brick mortar narrower and darker, brick redder
(P1 wall average); wing south face = plain party wall (LiDAR); notch and main-south bays moved to the aerial
measurements; roof units completed (LiDAR + aerial); projection lowered to its LiDAR height (roof 10.9, edge 11.0, the
main south parapet continues behind it) with a pale finish (aerial white band, no window marks); darker warm roof
membrane (aerial); north service door rebuilt to PS-SIGN (broad white surround, louvred white upper panel, head 2.05).
r02 pre-review rebuild 2 (research answers 1e22ef90): wing east face = three glazed bays (IGIO 2013 east-lean ortho,
D22); roof units placed on the 2018 nadir / 2023 south-lean orthos (LiDAR cells sit ~0.5 m east of GIS), fan pipe over
the main-south coping and down that wall; mortar, limestone and a separate pale base colour from P1-ORIG (1200 px).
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
REVISION = os.environ.get("PEIRCE_REVISION", "r01")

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

# ---- 2. delete first-pass exterior objects (direct members that are not interior and not the root)
to_delete = [o for o in coll.objects if o not in interior_objs and o.name != ROOT_NAME]
for o in to_delete:
    bpy.data.objects.remove(o, do_unlink=True)
REPORT_DATA["deleted"] = len(to_delete)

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

    def build(self, smooth=False):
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
        coll.objects.link(ob)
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
    "door": (0.0, 2.05, T),             # r02: PS-SIGN head level with the window heads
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
    "WingW": Face("WingW", "y", -3.50, -1, -12.71, -7.00 + T),     # r02: runs on behind the projection (parapet above it)
    "ProjS": Face("ProjS", "x", -9.00, -1, -10.00, -3.50, z1=PROJ_TOP),
    "ProjW": Face("ProjW", "y", -10.00, -1, -9.00, -7.00, z1=PROJ_TOP),
    "MainS": Face("MainS", "x", -7.00, -1, -19.65, -3.50 + T),      # r02: LiDAR parapet line 11.2-11.3 behind the projection
    "W": Face("W", "y", -19.65, -1, -7.00, 12.71),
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
# r02: NW group 0.15 m nearer the corner (PS-SIGN corner distance ~3.0 m), door in its first bay; the SC-SV groups get
# glazed middle-row windows of the east-face type (review_r01 finding 1)
for gc, p, tag in ((-15.15, 1.5, "PS-SIGN"), (-9.5, PITCH, "E:PS-SIGN"), (9.5, PITCH, "SC-SV"), (15.3, PITCH, "SC-SV")):
    for i, b in enumerate(group(gc, 3, p)):                        # north
        SCHED.append(("N", b, "door" if (tag == "PS-SIGN" and i == 0) else "dh_g", tag))
        SCHED.append(("N", b, "dh_m" if tag == "SC-SV" else "blind", tag))
        SCHED.append(("N", b, "dh_t", tag))
for gc, tag in ((8.7, "SC-SV"), (3.2, "A"), (-2.35, "A")):          # east
    for b in group(gc):
        SCHED.append(("E", b, "dh_g", tag))
        SCHED.append(("E", b, "dh_m", tag))
        SCHED.append(("E", b, "dh_t", tag))
# r02 notch north wall, aerial top-row runs fitted at pitch 1.54 (r02_evidence/aerial_lidar_r02.json): the three-bay
# group shows a second row of white-framed dark-glass windows, the four-bay group only its top row
for bays, mid in (((5.39, 6.93, 8.47, 10.01), "blind"), ((13.93, 15.47, 17.01), "dh_m")):
    for b in bays:
        for k in ("dh_g", mid, "dh_t"):
            SCHED.append(("NotchN", b, k, "AER"))
# r02b (D22, IGIO 2013 east-lean ortho): three bays at pitch 1.55 with top and glazed middle windows; the ground row is
# in shadow there (kept by analogy with the east face)
for b in (-7.75, -9.30, -10.85):
    SCHED.append(("WingE", b, "dh_g", "A"))
    SCHED.append(("WingE", b, "dh_m", "IGIO13"))
    SCHED.append(("WingE", b, "dh_t", "IGIO13"))
# r02: no WingS openings (party wall); no ProjS openings (aerial: no window marks)
for k in ("blind", "dh_t"):                                         # faces rising above the low zone
    SCHED.append(("WingW", -10.85, k, "A"))
    for b in (-15.97, -14.37, -12.77):                              # r02: aerial top row, pitch 1.6
        SCHED.append(("MainS", b, k, "AER"))


def _stable(s):
    h = 2166136261
    for ch in s:
        h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    return h


BLIND_LEVELS = [0.0, 0.0, 0.0, 0.18, 0.3, 0.45, 0.0, 0.62, 0.25, 0.85, 0.0, 0.38]


# r02: closed blinds on every notch top-row window in front of the mural (x range read from the mural objects)
from mathutils import Vector as _V
_mur = [o for o in interior_objs if o.name.startswith("Third-floor mural") and o.type == "MESH" and o.data.vertices]
MURAL_X = None
if _mur:
    _xs = [(o.matrix_world @ _V(c)).x for o in _mur for c in o.bound_box]
    MURAL_X = (round(min(_xs), 3), round(max(_xs), 3))
REPORT_DATA["mural_x_range"] = MURAL_X


def blind_for(face_key, a, kind):
    if face_key == "NotchN" and kind == "dh_t":
        lo, hi = MURAL_X if MURAL_X else (4.4, 11.8)
        if a + WIN_W / 2 > lo - 0.10 and a - WIN_W / 2 < hi + 0.10:
            return 1.0        # closed: the interior third-floor mural hangs behind these windows
    return BLIND_LEVELS[_stable("%s|%.2f|%s" % (face_key, a, kind)) % len(BLIND_LEVELS)]


openings = {k: [] for k in FACES}
for fk, a, kind, tag in SCHED:
    z0, z1, dep = ROWS[kind]
    w = DOOR_W if kind == "door" else WIN_W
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
         (-3.50, -9.00), (-10.00, -9.00), (-10.00, -7.00), (-19.65, -7.00)]
INSET_SIGN = [(1, -1), (-1, -1), (-1, 1), (-1, 1), (-1, 1), (1, 1), (1, 1), (1, 1), (1, 1), (1, 1)]


def inset_outline(t, outer=OUTER, signs=INSET_SIGN):
    return [(x + sx * t, y + sy * t) for (x, y), (sx, sy) in zip(outer, signs)]


# r02: the projection (x -10..-3.5, y -9..-7) is a lower volume (LiDAR edge 11.0, roof 10.9) in the angle of the main
# south wall and the wing west wall, whose parapets (LiDAR 11.2-11.4) run on behind it: high coping on OUTER_MAIN
OUTER_MAIN = [(-19.65, 12.71), (19.63, 12.71), (19.63, -6.50), (3.74, -6.50), (3.74, -12.71), (-3.50, -12.71),
              (-3.50, -7.00), (-19.65, -7.00)]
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
coping.build()

pcop = Acc("Peirce2 projection low coping (LiDAR 11.0)")
pcop.box(-10.04, -3.50, -9.04, -8.56, PROJ_TOP, PROJ_COP, "Peirce2 limestone", skip=("+x",))
pcop.box(-10.04, -9.56, -8.56, -7.00, PROJ_TOP, PROJ_COP, "Peirce2 limestone", skip=("-y", "+y"))
pcop.build()

roof = Acc("Peirce2 roof slab and membrane (LiDAR 10.81)")
roof.ngon_slab(inset_outline(T - 0.02, OUTER_MAIN, INSET_MAIN), ROOF - 0.21, ROOF, "Peirce2 roof membrane",
               "Peirce2 ceiling")
roof.box(-10.00 + T - 0.02, -3.48, -9.00 + T - 0.02, -6.98, PROJ_ROOF - 0.21, PROJ_ROOF, "Peirce2 roof membrane")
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
LOWPOLY = [(-19.65, -7.00), (-10.00, -7.00), (-10.00, -9.00), (-3.50, -9.00), (-3.50, -12.71), (-18.80, -12.71),
           (-18.80, -11.97), (-19.65, -11.97)]
low = Acc("Peirce2 low service enclosure (LiDAR 3.1 m)")
low.ngon_slab(LOWPOLY, LOWZ - 0.15, LOWZ, "Peirce2 roof membrane", "Peirce2 enclosure dark")
low.ngon_slab(LOWPOLY, 0.0, 0.02, "Peirce2 concrete", "Peirce2 concrete")
low.box(-19.72, -19.48, -11.52, -7.60, 2.80, LOWZ + 0.02, "Peirce2 metal grey")        # west fascia
# no two boxes share a same-facing face (coincident same-facing faces render black in Cycles: r01 coplanar check)
low.box(-19.72, -19.10, -7.60, -7.00, 0.0, LOWZ + 0.02, "Peirce2 pale base")           # pale pier (P1), 2 cm over the deck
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
notch.box(6.0, 12.0, -9.5, -7.25, 0.0, 0.88, "Peirce2 concrete")
notch.build()


# ---- 4. interior conflicts with the new envelope (visible-defect exception, brief 1.6) -------------
from mathutils import Matrix, Vector

TIN = T - 0.03   # containment tolerance: objects may reach 3 cm into the 0.40 m wall
INNER_RECTS = [
    (-19.65 + TIN, 19.63 - TIN, -6.50 + TIN, 12.71 - TIN),     # main block
    (-19.65 + TIN, 3.74 - TIN, -7.00 + TIN, -6.50 + TIN),      # west part reaches y -7.0
    (-10.00 + TIN, 3.74 - TIN, -9.00 + TIN, -7.00 + TIN),      # projection + wing
    (-3.50 + TIN, 3.74 - TIN, -12.71 + TIN, -9.00 + TIN),      # wing
]


def _inside(x, y):
    return any(r[0] - 1e-6 <= x <= r[1] + 1e-6 and r[2] - 1e-6 <= y <= r[3] + 1e-6 for r in INNER_RECTS)


def world_bbox(ob):
    if ob.type != "MESH" or not ob.data.vertices:
        p = ob.matrix_world.translation
        return (p.x, p.x, p.y, p.y, p.z, p.z)
    cs = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return (min(c.x for c in cs), max(c.x for c in cs), min(c.y for c in cs), max(c.y for c in cs),
            min(c.z for c in cs), max(c.z for c in cs))


# 4a. floor plates -> new inner outline (inset 0.38, 2 cm into the walls so no light leaks)
PLATE_OUTLINE = inset_outline(T - 0.02)
for ob in list(interior_objs):
    if ob.type == "MESH" and ob.name.startswith("Interior floor") and "GIS footprint" in ob.name:
        bb = world_bbox(ob)
        zw = bb[4]
        inv = ob.matrix_world.inverted()
        verts = [tuple(inv @ Vector((x, y, zw))) for x, y in PLATE_OUTLINE]
        area = sum(PLATE_OUTLINE[i][0] * PLATE_OUTLINE[(i + 1) % len(PLATE_OUTLINE)][1]
                   - PLATE_OUTLINE[(i + 1) % len(PLATE_OUTLINE)][0] * PLATE_OUTLINE[i][1]
                   for i in range(len(PLATE_OUTLINE)))
        face = list(range(len(verts))) if area > 0 else list(reversed(range(len(verts))))
        old = ob.data
        me = bpy.data.meshes.new(old.name + " (Peirce2 inner outline)")
        me.from_pydata(verts, [], [face])
        for m in old.materials:
            me.materials.append(m)
        me.update()
        ob.data = me
        REPORT_DATA["interior_reshaped"].append({"name": ob.name, "z": round(zw, 3), "old_bbox": [round(v, 3) for v in bb],
                                                 "reason": "full GIS-footprint plate floated over the low zone and crossed the new walls"})

# 4b. third-floor mural sat inside the new notch-wall thickness (y -6.36..-6.12): move 0.45 m north
MURAL_DY = 0.45
mural = [o for o in interior_objs if o.name.startswith("Third-floor mural")]
mural_set = set(mural)
for ob in mural:
    if ob.parent in mural_set:
        continue      # moves with its parent
    ob.matrix_world = Matrix.Translation((0.0, MURAL_DY, 0.0)) @ ob.matrix_world
    REPORT_DATA["interior_moved"].append({"name": ob.name, "dy": MURAL_DY,
                                          "reason": "inside the new 0.40 m notch north wall"})
bpy.context.view_layer.update()

# 4c. hide (do not delete) interior objects that would stick out of the new envelope
for ob in sorted(interior_objs, key=lambda o: o.name):
    if ob.name.startswith("Interior floor") and "GIS footprint" in ob.name:
        continue
    if ob.type not in ("MESH", "CURVE", "FONT", "SURFACE", "META"):
        continue
    x0, x1, y0, y1, z0, z1 = world_bbox(ob)
    pts = [(x, y) for x in (x0, (x0 + x1) / 2, x1) for y in (y0, (y0 + y1) / 2, y1)]
    bad = [p for p in pts if not _inside(*p)]
    above = z1 > ROOF - 0.21 + 1e-3
    if bad or above:
        ob.hide_render = True
        # eye-hide (hide_set) instead of hide_viewport: hide_viewport drops the object from the depsgraph, so after
        # a fresh open its runtime world matrix is identity (bbox at the origin, z -1.375) and sp_render's
        # bbox-based ground plane sank below the building
        try:
            ob.hide_set(True)
        except RuntimeError as exc:
            ob.hide_viewport = True
            REPORT_DATA["notes"].append("hide_set failed for %s (%r): used hide_viewport" % (ob.name, exc))
        ob["peirce2_hidden_reason"] = "outside the second-pass envelope" if bad else "above the roof slab"
        REPORT_DATA["interior_hidden"].append({"name": ob.name, "bbox": [round(v, 3) for v in (x0, x1, y0, y1, z0, z1)],
                                               "reason": ob["peirce2_hidden_reason"]})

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
                         "interior_kept": len(interior_objs),
                         "interior_hidden": len(REPORT_DATA["interior_hidden"]),
                         "new_exterior_objects": len(REPORT_DATA["created"]),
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
