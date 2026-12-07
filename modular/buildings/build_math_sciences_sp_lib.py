# Math Sciences second pass - helper library (Blender 5.x). Loaded by build_math_sciences_second_pass.py.
import bpy, bmesh, math
from mathutils import Vector, Matrix

PFX = "MATH_SP_"
MATS = {}
# Evidence tag per generated part (custom prop math_sp_evidence; counted by fresh_open_check.py)
EVIDENCE = {
    "Tower": "GIS footprint + LiDAR 2018 heights + photos HIST823/HIST824/STATS (brick, strips, singles)",
    "Windows": "photo STATS (paired strips, 2 panes/floor) + HIST823/HIST824 + GIS/LiDAR positions",
    "Coping": "LiDAR 2018 coping heights + photos HIST823/STATS",
    "Roof": "LiDAR 2018 heightmap + z20 aerial (roof layout; 35.5 m element nature unverified)",
    "Ground": "GIS footprint ring + LiDAR 2018 + photos HIST823/STATS (canopies, projections, north wing)",
    "GlazingSupport": "glazing support behind windows (exterior work, not an interior model)",
}


def _bsdf(nt, color, rough, metal, spec):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    try:
        b.inputs["Specular IOR Level"].default_value = spec
    except Exception:
        pass
    return b


def _new_mat(name, color):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    m.diffuse_color = (color[0], color[1], color[2], 1.0)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    return m, nt, out


def principled(name, color, rough=0.5, metal=0.0, spec=0.5, emit=None, emit_strength=0.0):
    m, nt, out = _new_mat(name, color)
    b = _bsdf(nt, color, rough, metal, spec)
    if emit is not None:
        b.inputs["Emission Color"].default_value = (emit[0], emit[1], emit[2], 1.0)
        b.inputs["Emission Strength"].default_value = emit_strength
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    MATS[name] = m
    return m


def glass_mat(name, tint=(0.30, 0.33, 0.35)):
    """Thin architectural glass: tinted transparent + dielectric reflection (no refraction offset)."""
    m, nt, out = _new_mat(name, (0.08, 0.09, 0.10))
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (tint[0], tint[1], tint[2], 1.0)
    rf = _bsdf(nt, (0.0, 0.0, 0.0), 0.04, 0.0, 0.6)
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tr.outputs[0], add.inputs[0])
    nt.links.new(rf.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    MATS[name] = m
    return m


def brick_mat(name, c1, c2, mortar, scale_u=1.0):
    """Procedural running-bond brick in UV metres (u along wall, v = height)."""
    m, nt, out = _new_mat(name, c1)
    b = _bsdf(nt, c1, 0.82, 0.0, 0.3)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.squash = 1.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.0095
    br.inputs["Brick Width"].default_value = 0.2125
    br.inputs["Row Height"].default_value = 0.0677
    br.inputs["Mortar"].default_value = (mortar[0], mortar[1], mortar[2], 1.0)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    r1 = nt.nodes.new("ShaderNodeValToRGB")
    r1.color_ramp.elements[0].color = (c1[0], c1[1], c1[2], 1.0)
    r1.color_ramp.elements[1].color = (c2[0], c2[1], c2[2], 1.0)
    nt.links.new(tc.outputs["UV"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], r1.inputs["Fac"])
    nt.links.new(r1.outputs["Color"], br.inputs["Color1"])
    br.inputs["Color2"].default_value = (c2[0] * 0.9, c2[1] * 0.9, c2[2] * 0.9, 1.0)
    nt.links.new(tc.outputs["UV"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.004
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    MATS[name] = m
    return m


def ribbed_mat(name, color, pitch=0.30):
    """Light ribbed metal panel: wave bump along u."""
    m, nt, out = _new_mat(name, color)
    b = _bsdf(nt, color, 0.45, 0.35, 0.5)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs[0])
    mth = nt.nodes.new("ShaderNodeMath")
    mth.operation = "SINE"
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 2.0 * math.pi / pitch
    nt.links.new(sep.outputs["X"], mul.inputs[0])
    nt.links.new(mul.outputs[0], mth.inputs[0])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.01
    nt.links.new(mth.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    MATS[name] = m
    return m


class MB:
    """Per-material face accumulator -> one object per material."""

    def __init__(self, part):
        self.part = part
        self.d = {}

    def face(self, mat, pts):
        if len(pts) < 3:
            return
        v, f = self.d.setdefault(mat, ([], []))
        base = len(v)
        v.extend([tuple(p) for p in pts])
        f.append(tuple(range(base, base + len(pts))))

    def quad_v(self, mat, A, B, z0, z1, flip=False):
        """Vertical quad from plan points A->B (outward normal = right-hand of A->B for CCW)."""
        if z1 - z0 < 1e-5:
            return
        p = [(A[0], A[1], z0), (B[0], B[1], z0), (B[0], B[1], z1), (A[0], A[1], z1)]
        self.face(mat, p[::-1] if flip else p)

    def hrect(self, mat, x0, x1, y0, y1, z, up=True):
        p = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
        self.face(mat, p if up else p[::-1])

    def box(self, mat, x0, x1, y0, y1, z0, z1, skip=(), mats=None):
        if x1 - x0 < 1e-5 or y1 - y0 < 1e-5 or z1 - z0 < 1e-5:
            return
        mm = mats or {}
        g = lambda k: mm.get(k, mat)
        if "-x" not in skip:
            self.face(g("-x"), [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)])
        if "+x" not in skip:
            self.face(g("+x"), [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)])
        if "-y" not in skip:
            self.face(g("-y"), [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)])
        if "+y" not in skip:
            self.face(g("+y"), [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)])
        if "-z" not in skip:
            self.face(g("-z"), [(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)])
        if "+z" not in skip:
            self.face(g("+z"), [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])

    def prism(self, mat, poly, z0, z1, top=True, bottom=True, side_mat=None, top_mat=None):
        """Extruded CCW polygon."""
        n = len(poly)
        for i in range(n):
            A, B = poly[i], poly[(i + 1) % n]
            self.quad_v(side_mat or mat, A, B, z0, z1)
        if top:
            self.face(top_mat or mat, [(x, y, z1) for x, y in poly])
        if bottom:
            self.face(mat, [(x, y, z0) for x, y in poly][::-1])

    def build(self, coll, root, merge=0.0005):
        objs = []
        for mat, (v, f) in self.d.items():
            if not f:
                continue
            name = PFX + self.part + "_" + mat.replace(PFX, "")
            me = bpy.data.meshes.new(name)
            me.from_pydata(v, [], f)
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=merge)
            uv = bm.loops.layers.uv.verify()
            for fc in bm.faces:
                n = fc.normal
                if abs(n.z) < 0.6:
                    t = Vector((-n.y, n.x, 0.0))
                    if t.length < 1e-6:
                        t = Vector((1, 0, 0))
                    t.normalize()
                    for lp in fc.loops:
                        co = lp.vert.co
                        lp[uv].uv = (co.x * t.x + co.y * t.y, co.z)
                else:
                    for lp in fc.loops:
                        co = lp.vert.co
                        lp[uv].uv = (co.x, co.y)
            bm.to_mesh(me)
            bm.free()
            me.materials.append(MATS[mat])
            ob = bpy.data.objects.new(name, me)
            coll.objects.link(ob)
            ob.parent = root
            ob.matrix_parent_inverse = Matrix.Identity(4)
            ob["math_sp_evidence"] = EVIDENCE.get(self.part, "second pass exterior (see reference_index.json)")
            objs.append(ob)
        return objs


def rect_fill(u0, u1, z0, z1, holes):
    """Decompose rectangle [u0,u1]x[z0,z1] minus axis-aligned holes into rectangles (column sweep)."""
    us = sorted(set([u0, u1] + [h[0] for h in holes] + [h[1] for h in holes]))
    us = [u for u in us if u0 - 1e-9 <= u <= u1 + 1e-9]
    out = []
    for a, b in zip(us[:-1], us[1:]):
        if b - a < 1e-6:
            continue
        mid = 0.5 * (a + b)
        hs = sorted([(h[2], h[3]) for h in holes if h[0] < mid < h[1]])
        z = z0
        for hz0, hz1 in hs:
            if hz0 > z + 1e-6:
                out.append((a, b, z, min(hz0, z1)))
            z = max(z, hz1)
        if z1 > z + 1e-6:
            out.append((a, b, z, z1))
    return out


class Facade:
    """A planar facade: plan line A->B (CCW building => outward normal to the right)."""

    def __init__(self, A, B):
        self.A = Vector((A[0], A[1], 0.0))
        self.B = Vector((B[0], B[1], 0.0))
        d = self.B - self.A
        self.L = d.length
        self.t = d.normalized()
        self.n = Vector((self.t.y, -self.t.x, 0.0))  # outward for CCW

    def P(self, u, z, depth=0.0):
        p = self.A + self.t * u - self.n * depth
        return (p.x, p.y, z)

    def rect(self, mb, mat, u0, u1, z0, z1, depth=0.0, inward=False):
        pts = [self.P(u0, z0, depth), self.P(u1, z0, depth), self.P(u1, z1, depth), self.P(u0, z1, depth)]
        mb.face(mat, pts[::-1] if inward else pts)

    def wall(self, mb, mat, u0, u1, z0, z1, holes, depth=0.0):
        for a, b, c, d in rect_fill(u0, u1, z0, z1, holes):
            self.rect(mb, mat, a, b, c, d, depth)

    def reveal(self, mb, mat, u0, u1, z0, z1, d0, d1, sides="lrbt"):
        """Reveal surfaces of an opening between depths d0..d1, facing into the opening."""
        if "l" in sides:  # left jamb at u0 faces +t
            mb.face(mat, [self.P(u0, z0, d1), self.P(u0, z0, d0), self.P(u0, z1, d0), self.P(u0, z1, d1)])
        if "r" in sides:
            mb.face(mat, [self.P(u1, z0, d0), self.P(u1, z0, d1), self.P(u1, z1, d1), self.P(u1, z1, d0)])
        if "b" in sides:  # sill faces up
            mb.face(mat, [self.P(u0, z0, d0), self.P(u0, z0, d1), self.P(u1, z0, d1), self.P(u1, z0, d0)])
        if "t" in sides:  # head faces down
            mb.face(mat, [self.P(u0, z1, d1), self.P(u0, z1, d0), self.P(u1, z1, d0), self.P(u1, z1, d1)])

    def slab(self, mb, mat, u0, u1, z0, z1, d0, d1):
        """Box in facade coordinates (u0..u1, z0..z1, depth d0..d1; negative depth = proud)."""
        c = [self.P(u, z, d) for d in (d0, d1) for z in (z0, z1) for u in (u0, u1)]
        # indices: d0: (z0:u0=0,u1=1),(z1:u0=2,u1=3); d1: 4..7
        F = [(0, 1, 3, 2), (5, 4, 6, 7), (4, 0, 2, 6), (1, 5, 7, 3), (2, 3, 7, 6), (4, 5, 1, 0)]
        for q in F:
            mb.face(mat, [c[i] for i in q])
