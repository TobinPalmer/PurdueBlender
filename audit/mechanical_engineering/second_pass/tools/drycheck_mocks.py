"""Plain-Python stand-ins for bpy / bmesh / mathutils so a second-pass builder can be dry-run outside Blender.

Used by drycheck_builder.py to catch logic errors (tuple shapes, keyword names, missing material keys, Vector size
mixes), shader socket names unknown to Blender 4.x/5.x, and geometry problems before a build waits hours for a
Blender slot. Nothing here talks to Blender; a clean dry run is not a substitute for the real build and reopen check.
"""
import math
import os
import sys
import types

WARN = []  # (kind, message)


def warn(kind, msg):
    WARN.append((kind, msg))


# ------------------------------------------------------------------ mathutils
class Vector:
    def __init__(self, seq=(0.0, 0.0, 0.0)):
        self._v = [float(x) for x in seq]
        if not 2 <= len(self._v) <= 4:
            raise ValueError("Vector(): 2-4 items expected, got %d" % len(self._v))

    def _ax(i):
        def g(s):
            if i >= len(s._v):
                raise AttributeError("Vector axis %d out of range for a %dD vector" % (i, len(s._v)))
            return s._v[i]

        def st(s, val):
            s._v[i] = float(val)
        return property(g, st)

    x, y, z, w = _ax(0), _ax(1), _ax(2), _ax(3)

    @property
    def xy(self):
        return Vector(self._v[:2])

    @property
    def xyz(self):
        return Vector(self._v[:3])

    def __len__(self):
        return len(self._v)

    def __iter__(self):
        return iter(list(self._v))

    def __getitem__(self, i):
        r = self._v[i]
        return tuple(r) if isinstance(i, slice) else r

    def __setitem__(self, i, val):
        self._v[i] = float(val)

    def _vec(self, o, op):   # mathutils: + and - need two Vectors of the same size
        if not isinstance(o, Vector):
            raise AttributeError("Vector %s: (Vector %s %s) invalid type for this operation" % (op, op, type(o).__name__))
        if len(o) != len(self._v):
            raise AttributeError("Vector %s: vectors must have the same dimensions (%d vs %d)" % (op, len(self._v), len(o)))
        return o._v

    def _seq(self, o):
        b = [float(x) for x in o]
        if len(b) != len(self._v):
            raise ValueError("Vector: sequence size %d does not match %d" % (len(b), len(self._v)))
        return b

    def __add__(self, o):
        return Vector([a + b for a, b in zip(self._v, self._vec(o, "+"))])

    def __radd__(self, o):
        return self.__add__(o)

    def __sub__(self, o):
        return Vector([a - b for a, b in zip(self._v, self._vec(o, "-"))])

    def __rsub__(self, o):
        return Vector([b - a for a, b in zip(self._v, self._vec(o, "-"))])

    def __mul__(self, s):
        if isinstance(s, Vector):
            return Vector([a * b for a, b in zip(self._v, self._vec(s, "*"))])
        if isinstance(s, (int, float)):
            return Vector([a * s for a in self._v])
        return NotImplemented

    def __rmul__(self, s):
        return self.__mul__(s)

    def __truediv__(self, s):
        return Vector([a / float(s) for a in self._v])

    def __neg__(self):
        return Vector([-a for a in self._v])

    def __matmul__(self, o):
        return self.dot(o)

    def __eq__(self, o):
        try:
            return len(o) == len(self._v) and all(abs(a - b) < 1e-9 for a, b in zip(self._v, o))
        except TypeError:
            return False

    __hash__ = None

    def dot(self, o):
        return sum(a * b for a, b in zip(self._v, self._seq(o)))

    def cross(self, o):
        a, b = self._v, self._seq(o)
        if len(a) == 2:
            return a[0] * b[1] - a[1] * b[0]
        if len(a) != 3:
            raise ValueError("Vector.cross(): 2D or 3D vectors only")
        return Vector((a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]))

    @property
    def length(self):
        return math.sqrt(sum(a * a for a in self._v))

    @property
    def length_squared(self):
        return sum(a * a for a in self._v)

    def normalized(self):
        L = self.length
        return Vector([a / L for a in self._v]) if L > 0 else self.copy()

    def normalize(self):
        L = self.length
        if L > 0:
            self._v = [a / L for a in self._v]

    def copy(self):
        return Vector(self._v)

    def to_3d(self):
        return Vector((self._v + [0.0, 0.0])[:3])

    def to_2d(self):
        return Vector(self._v[:2])

    def to_tuple(self, precision=-1):
        return tuple(self._v if precision < 0 else [round(a, precision) for a in self._v])

    def lerp(self, o, f):
        return Vector([a + (b - a) * f for a, b in zip(self._v, self._seq(o))])

    def angle(self, o, fallback=None):
        b = Vector(self._seq(o))
        d = self.length * b.length
        if d == 0:
            if fallback is None:
                raise ValueError("Vector.angle(): zero length vector")
            return fallback
        return math.acos(max(-1.0, min(1.0, self.dot(b) / d)))

    def freeze(self):
        return self

    def __repr__(self):
        return "Vector((%s))" % ", ".join("%.4f" % a for a in self._v)


class Matrix:
    def __init__(self, rows=None):
        self.rows = ([[float(x) for x in r] for r in rows] if rows is not None else
                     [[float(i == j) for j in range(4)] for i in range(4)])

    @staticmethod
    def Identity(n):
        return Matrix([[float(i == j) for j in range(n)] for i in range(n)])

    @staticmethod
    def Translation(v):
        m = Matrix.Identity(4)
        v = list(v) + [0.0] * (3 - len(v))
        for i in range(3):
            m.rows[i][3] = float(v[i])
        return m

    def __getitem__(self, i):
        return self.rows[i]

    def copy(self):
        return Matrix(self.rows)

    def __matmul__(self, o):
        n = len(self.rows)
        if isinstance(o, Matrix):
            return Matrix([[sum(self.rows[i][k] * o.rows[k][j] for k in range(n)) for j in range(n)] for i in range(n)])
        v = list(o) + ([1.0] if len(o) == n - 1 else [])
        r = [sum(self.rows[i][k] * v[k] for k in range(n)) for i in range(n)]
        return Vector(r[:len(o)])

    def inverted(self):
        n = len(self.rows)
        a = [r[:] + [float(i == j) for j in range(n)] for i, r in enumerate(self.rows)]
        for c in range(n):
            p = max(range(c, n), key=lambda r: abs(a[r][c]))
            if abs(a[p][c]) < 1e-12:
                raise ValueError("Matrix.inverted(): singular")
            a[c], a[p] = a[p], a[c]
            f = a[c][c]
            a[c] = [x / f for x in a[c]]
            for r in range(n):
                if r != c:
                    g = a[r][c]
                    a[r] = [x - g * y for x, y in zip(a[r], a[c])]
        return Matrix([r[n:] for r in a])


def tessellate_polygon(rings):
    n = len(rings[0])
    return [(0, i, i + 1) for i in range(1, n - 1)]


# ------------------------------------------------------------------ bmesh
class _UV:
    __slots__ = ("uv",)

    def __init__(self):
        self.uv = (0.0, 0.0)


class BMVert:
    def __init__(self, co):
        co = list(co)
        if len(co) != 3:
            raise ValueError("BMVertSeq.new(): 3D coordinate expected, got %d items" % len(co))
        self.co = Vector(co)


class BMLoop:
    def __init__(self, v):
        self.vert, self._l = v, {}

    def __getitem__(self, layer):
        return self._l.setdefault(layer, _UV())


class BMFace:
    def __init__(self, verts):
        verts = list(verts)
        if len(verts) < 3 or len({id(v) for v in verts}) != len(verts):
            raise ValueError("BMFaceSeq.new(): invalid vertex list")
        self.verts, self.loops = verts, [BMLoop(v) for v in verts]


class _Seq(list):
    def __init__(self, cls):
        super().__init__()
        self._cls = cls

    def new(self, arg):
        x = self._cls(arg)
        self.append(x)
        return x

    def ensure_lookup_table(self):
        pass


class BMesh:
    def __init__(self):
        self.verts, self.faces = _Seq(BMVert), _Seq(BMFace)
        self.loops = types.SimpleNamespace(layers=types.SimpleNamespace(
            uv=types.SimpleNamespace(new=lambda name="UVMap": name)))

    def to_mesh(self, me):
        me.vertices = [types.SimpleNamespace(co=v.co) for v in self.verts]
        me.n_faces = len(self.faces)

    def free(self):
        pass


# ------------------------------------------------------------------ shader nodes (socket names of Blender 4.x / 5.x)
_PBSDF = ["Base Color", "Metallic", "Roughness", "IOR", "Alpha", "Normal", "Weight", "Subsurface Weight",
          "Subsurface Radius", "Subsurface Scale", "Subsurface IOR", "Subsurface Anisotropy", "Specular IOR Level",
          "Specular Tint", "Anisotropic", "Anisotropic Rotation", "Tangent", "Transmission Weight", "Coat Weight",
          "Coat Roughness", "Coat IOR", "Coat Tint", "Coat Normal", "Sheen Weight", "Sheen Roughness", "Sheen Tint",
          "Emission Color", "Emission Strength", "Thin Film Thickness", "Thin Film IOR", "Diffuse Roughness"]
SOCKETS = {
    "ShaderNodeOutputMaterial": (["Surface", "Volume", "Displacement", "Thickness"], []),
    "ShaderNodeBsdfPrincipled": (_PBSDF, ["BSDF"]),
    "ShaderNodeTexCoord": ([], ["Generated", "Normal", "UV", "Object", "Camera", "Window", "Reflection"]),
    "ShaderNodeMapping": (["Vector", "Location", "Rotation", "Scale"], ["Vector"]),
    "ShaderNodeTexBrick": (["Vector", "Color1", "Color2", "Mortar", "Scale", "Mortar Size", "Mortar Smooth", "Bias",
                            "Brick Width", "Row Height"], ["Color", "Fac"]),
    "ShaderNodeTexChecker": (["Vector", "Color1", "Color2", "Scale"], ["Color", "Fac"]),
    "ShaderNodeTexNoise": (["Vector", "W", "Scale", "Detail", "Roughness", "Lacunarity", "Offset", "Gain",
                            "Distortion"], ["Fac", "Color"]),
    "ShaderNodeValToRGB": (["Fac"], ["Color", "Alpha"]),
    "ShaderNodeBump": (["Strength", "Distance", "Filter Width", "Height", "Normal"], ["Normal"]),
    "ShaderNodeEmission": (["Color", "Strength", "Weight"], ["Emission"]),
    "ShaderNodeBsdfTransparent": (["Color", "Weight"], ["BSDF"]),
    "ShaderNodeBsdfGlossy": (["Color", "Roughness", "Anisotropy", "Rotation", "Normal", "Tangent", "Weight"], ["BSDF"]),
    "ShaderNodeBsdfDiffuse": (["Color", "Roughness", "Normal", "Weight"], ["BSDF"]),
    "ShaderNodeFresnel": (["IOR", "Normal"], ["Fac"]),
    "ShaderNodeLayerWeight": (["Blend", "Normal"], ["Fresnel", "Facing"]),
    "ShaderNodeMath": (["Value", "Value_001", "Value_002"], ["Value"]),
    "ShaderNodeMixShader": (["Fac", "Shader", "Shader_001"], ["Shader"]),
    "ShaderNodeAddShader": (["Shader", "Shader_001"], ["Shader"]),
    "ShaderNodeMixRGB": (["Fac", "Color1", "Color2"], ["Color"]),
    "ShaderNodeRGB": ([], ["Color"]),
    "ShaderNodeValue": ([], ["Value"]),
}
TYPES = {"ShaderNodeBsdfPrincipled": "BSDF_PRINCIPLED", "ShaderNodeTexBrick": "TEX_BRICK", "ShaderNodeTexCoord":
         "TEX_COORD", "ShaderNodeOutputMaterial": "OUTPUT_MATERIAL", "ShaderNodeMapping": "MAPPING", "ShaderNodeBump":
         "BUMP", "ShaderNodeTexChecker": "TEX_CHECKER", "ShaderNodeTexNoise": "TEX_NOISE", "ShaderNodeValToRGB":
         "VALTORGB", "ShaderNodeEmission": "EMISSION", "ShaderNodeMath": "MATH", "ShaderNodeMixShader": "MIX_SHADER"}


class Socket:
    def __init__(self, node, name, kind):
        self.node, self.name, self.kind, self.default_value = node, name, kind, None


class Sockets:
    def __init__(self, node, names, kind):
        self.node, self.names, self.kind, self._s = node, names, kind, {}

    def __getitem__(self, key):
        names = self.names
        if isinstance(key, int):
            if names is not None and not -len(names) <= key < len(names):
                warn("socket", "%s index %d out of range on %s" % (self.kind, key, self.node.bl_idname))
            name = names[key] if names and -len(names) <= key < len(names) else "#%d" % key
        else:
            if names is not None and key not in names:
                warn("socket", "unknown %s socket %r on %s (Blender raises KeyError)" % (self.kind, key,
                                                                                        self.node.bl_idname))
            name = key
        return self._s.setdefault(name, Socket(self.node, name, self.kind))

    def get(self, key, default=None):
        return self[key] if self.names is None or key in self.names else default

    def __len__(self):
        return len(self.names or [])


class _Elem:
    def __init__(self, pos):
        self.position, self.color, self.alpha = pos, (0.0, 0.0, 0.0, 1.0), 1.0


class _Elems(list):
    def new(self, pos):
        e = _Elem(pos)
        self.append(e)
        return e


class Node:
    def __init__(self, idname):
        if idname not in SOCKETS:
            warn("node", "node type %s not validated by drycheck" % idname)
        ins, outs = SOCKETS.get(idname, (None, None))
        self.bl_idname, self.type, self.name, self.label = idname, TYPES.get(idname, idname.upper()), idname, ""
        self.inputs, self.outputs = Sockets(self, ins, "input"), Sockets(self, outs, "output")
        self.location = (0.0, 0.0)
        if idname == "ShaderNodeValToRGB":
            self.color_ramp = types.SimpleNamespace(elements=_Elems([_Elem(0.0), _Elem(1.0)]), interpolation="LINEAR")


class _Nodes(list):
    def new(self, idname):
        n = Node(idname)
        self.append(n)
        return n

    def get(self, name, default=None):
        return next((n for n in self if n.name == name), default)

    def clear(self):
        del self[:]


class _Links(list):
    def new(self, a, b):
        if not isinstance(a, Socket) or not isinstance(b, Socket):
            raise TypeError("links.new(): two sockets expected")
        if a.kind != "output" or b.kind != "input":
            warn("link", "link %s.%s -> %s.%s is not output -> input" % (a.node.bl_idname, a.name, b.node.bl_idname,
                                                                      b.name))
        self.append((a, b))
        return types.SimpleNamespace(from_socket=a, to_socket=b)


class NodeTree:
    def __init__(self):
        self.nodes, self.links = _Nodes(), _Links()
        self.nodes.new("ShaderNodeOutputMaterial").name = "Material Output"
        self.nodes.new("ShaderNodeBsdfPrincipled").name = "Principled BSDF"


# ------------------------------------------------------------------ ID data
class Material:
    def __init__(self, name):
        self.name, self.use_nodes, self.node_tree, self.users = name, True, NodeTree(), 1
        self.diffuse_color = (0.8, 0.8, 0.8, 1.0)


class Mesh:
    def __init__(self, name):
        self.name, self.materials, self.vertices, self.users, self.n_faces = name, [], [], 1, 0

    def update(self):
        pass

    def validate(self, **k):
        return False

    def transform(self, m):
        for v in self.vertices:
            v.co = m @ v.co


class Curve:
    def __init__(self, name, type="FONT"):
        self.name, self.type, self.materials, self.users = name, type, [], 1
        self.body, self.size, self.align_x, self.extrude = "", 1.0, "LEFT", 0.0


class Object:
    def __init__(self, name, data):
        self.name, self.data = name, data
        self.type = ("EMPTY" if data is None else "MESH" if isinstance(data, Mesh) else
                     "FONT" if isinstance(data, Curve) else "OTHER")
        self.parent, self.location, self.rotation_euler, self.scale = None, Vector((0, 0, 0)), (0, 0, 0), (1, 1, 1)
        self.hide_render = self.hide_viewport = False
        self.users_collection = []
        self.matrix_parent_inverse, self.matrix_world = Matrix.Identity(4), Matrix.Identity(4)


class _CollObjects(list):
    def __init__(self, coll):
        super().__init__()
        self.coll = coll

    def link(self, ob):
        if any(o is ob for o in self):
            raise RuntimeError("Object '%s' already in collection '%s'" % (ob.name, self.coll.name))
        self.append(ob)
        ob.users_collection.append(self.coll)

    def unlink(self, ob):
        self.remove(ob)
        ob.users_collection.remove(self.coll)


class _Children(list):
    def link(self, c):
        self.append(c)

    def unlink(self, c):
        self.remove(c)


class Collection:
    def __init__(self, name):
        self.name, self.objects, self.children = name, None, _Children()
        self.objects = _CollObjects(self)
        self.hide_render = self.hide_viewport = False

    @property
    def all_objects(self):
        out, seen = [], set()
        for o in list(self.objects) + [o for c in self.children for o in c.all_objects]:
            if id(o) not in seen:
                seen.add(id(o))
                out.append(o)
        return out


class IDColl:
    def __init__(self, factory, kind):
        self._d, self._f, self.kind = {}, factory, kind

    def new(self, name, *a, **k):
        if len(name.encode("utf-8")) > 63:
            warn("name", "%s name longer than 63 bytes (Blender truncates it): %s" % (self.kind, name))
        nm, n = name, 0
        while nm in self._d:
            n += 1
            nm = "%s.%03d" % (name, n)
        if n:
            warn("dup", "%s %r already exists; Blender names the new one %r" % (self.kind, name, nm))
        x = self._f(nm, *a, **k)
        self._d[nm] = x
        return x

    def get(self, name, default=None):
        return self._d.get(name, default)

    def __getitem__(self, name):
        return self._d[name]

    def __contains__(self, name):
        return name in self._d

    def __iter__(self):
        return iter(list(self._d.values()))

    def __len__(self):
        return len(self._d)

    def remove(self, x, do_unlink=True):
        self._d.pop(x.name, None)
        for c in list(getattr(x, "users_collection", [])):
            c.objects.unlink(x)


def install(filepath):
    """Register fake bpy / bmesh / mathutils modules in sys.modules; returns the fake bpy."""
    mu = types.ModuleType("mathutils")
    mu.Vector, mu.Matrix = Vector, Matrix
    geo = types.ModuleType("mathutils.geometry")
    geo.tessellate_polygon = tessellate_polygon
    mu.geometry = geo
    bm = types.ModuleType("bmesh")
    bm.new = BMesh
    bm.ops = types.SimpleNamespace(remove_doubles=lambda bm_, verts=None, dist=0.0: None)
    bpy = types.ModuleType("bpy")
    bpy.data = types.SimpleNamespace(
        materials=IDColl(Material, "material"), meshes=IDColl(Mesh, "mesh"), objects=IDColl(Object, "object"),
        collections=IDColl(Collection, "collection"), curves=IDColl(Curve, "curve"),
        images=IDColl(lambda n: None, "image"), libraries=IDColl(lambda n: None, "library"),
        scenes=IDColl(lambda n: None, "scene"), filepath=filepath)
    bpy.context = types.SimpleNamespace(view_layer=types.SimpleNamespace(update=lambda: None))
    bpy.ops = types.SimpleNamespace(wm=types.SimpleNamespace(
        save_as_mainfile=lambda **k: print("DRYCHECK: save_as_mainfile skipped", k)))
    bpy.path = types.SimpleNamespace(basename=os.path.basename)
    sys.modules.update({"mathutils": mu, "mathutils.geometry": geo, "bmesh": bm, "bpy": bpy})
    return bpy
