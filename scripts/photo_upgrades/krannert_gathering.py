"""Blender --python krannert_gathering.py -- SOURCE.blend OUTPUT.blend.

Parrish Library, second floor. Purdue MEL furniture plan and booth photograph.
Positions within the strip are estimated. The drawing is not to scale.
"""

import hashlib
import sys
from itertools import pairwise
from math import cos, pi, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "fcd7c041830d4fbac6b44a22d44389a7944a280c3fd750dd204e685652915815"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()
floor = bpy.data.objects["KRAN_Int_Slabs_carpet_light"]
ceil = bpy.data.objects["KRAN_Int_2F_Ceil_int_ceil_dark"]
collection = bpy.data.objects["KRAN_Int_2F_Parrish_int_oak"].users_collection[0]


# Local copies keep the existing grid and weave outside the study strip.
def patch(obj, indices, top):
    mesh = obj.data
    mat = mesh.materials[0].copy()
    mat.name = "KRAN_Parrish_" + ("IvoryTile" if top else "WarmFloor")
    mesh.materials.append(mat)
    for i in indices:
        face = mesh.polygons[i]
        assert abs(face.center.z - (8.70 if top else 4.60)) < 0.001
        face.material_index = len(mesh.materials) - 1
    tree = mat.node_tree
    nodes = tree.nodes
    link = tree.links.new
    xyz = nodes.new("ShaderNodeSeparateXYZ")
    link(nodes["Texture Coordinate"].outputs["Object"], xyz.inputs[0])
    mask = None
    for axis, op, limit in [
        ("X", "GREATER_THAN", 7.4),
        ("X", "LESS_THAN", 21.86),
        ("Y", "LESS_THAN", 3.1),
    ]:
        test = nodes.new("ShaderNodeMath")
        test.operation = op
        link(xyz.outputs[axis], test.inputs[0])
        test.inputs[1].default_value = limit
        if mask is None:
            mask = test.outputs[0]
        else:
            mul = nodes.new("ShaderNodeMath")
            mul.operation = "MULTIPLY"
            link(mask, mul.inputs[0])
            link(test.outputs[0], mul.inputs[1])
            mask = mul.outputs[0]
    mix = nodes.new("ShaderNodeMixRGB")
    link(mask, mix.inputs[0])
    color = nodes["Principled BSDF"].inputs["Base Color"]
    link(color.links[0].from_socket, mix.inputs[1])
    if top:
        ivory = nodes.new("ShaderNodeMixRGB")
        ivory.inputs[1].default_value = (0.81, 0.78, 0.72, 1)
        ivory.inputs[2].default_value = (0.36, 0.34, 0.31, 1)
        link(nodes["Brick Texture"].outputs["Fac"], ivory.inputs[0])
        link(ivory.outputs[0], mix.inputs[2])
    else:
        warm = nodes.new("ShaderNodeMixRGB")
        warm.inputs[1].default_value = (0.68, 0.555, 0.39, 1)
        warm.inputs[2].default_value = (0.73, 0.61, 0.45, 1)
        link(nodes["Wave Texture"].outputs["Fac"], warm.inputs[0])
        link(warm.outputs[0], mix.inputs[2])
    link(mix.outputs[0], color)


patch(floor, [25], False)
patch(ceil, [0, 12], True)


def surface(name, rgb, metal, roughness):
    mat = bpy.data.materials.new("KRAN_Parrish_" + name)
    mat.diffuse_color = (*rgb, 1)
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = mat.diffuse_color
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


materials = [
    surface("Carmine", (0.43, 0.034, 0.023), 0, 0.31),
    surface("BrushedSteel", (0.56, 0.57, 0.58), 0.78, 0.23),
    surface("Graphite", (0.092, 0.074, 0.062), 0.08, 0.39),
]
bm = bmesh.new()


def tube(a, b, r, slot=1, end=None):
    a, b = Vector(a), Vector(b)
    vec = b - a
    vertices = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=48 if r > 0.10 else 12,
        radius1=r,
        radius2=r if end is None else end,
        depth=vec.length,
        matrix=Matrix.Translation((a + b) / 2)
        @ vec.to_track_quat("Z", "Y").to_matrix().to_4x4(),
    )["verts"]
    for v in vertices:
        for f in v.link_faces:
            f.material_index = slot
            f.smooth = len(f.verts) == 4


def save(name):
    bm.normal_update()
    assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
    assert all(f.calc_area() > 1e-9 for f in bm.faces)
    data = bpy.data.meshes.new(name)
    bm.to_mesh(data)
    bm.clear()
    for mat in materials:
        data.materials.append(mat)
    assert not data.validate()
    return data


# Shallow spun pedestal foot and narrow trim under the top.
tube((0, 0, 0), (0, 0, 0.018), 0.31)
tube((0, 0, 0.018), (0, 0, 0.044), 0.31, 1, 0.055)
tube((0, 0, 0.03), (0, 0, 0.702), 0.04)
tube((0, 0, 0.66), (0, 0, 0.705), 0.04, 1, 0.16)
tube((0, 0, 0.705), (0, 0, 0.713), 0.456)
tube((0, 0, 0.713), (0, 0, 0.744), 0.465, 2)
table = save("KRAN_Parrish_GroupTable")

# Continuous dished shell with a curved back and rolled front edge.
profiles = [
    (-0.222, 0.427, 0.185),
    (-0.217, 0.446, 0.207),
    (-0.195, 0.455, 0.224),
    (-0.10, 0.448, 0.229),
    (0.04, 0.438, 0.222),
    (0.135, 0.444, 0.21),
    (0.178, 0.468, 0.203),
    (0.197, 0.505, 0.20),
    (0.211, 0.575, 0.205),
    (0.236, 0.68, 0.218),
    (0.253, 0.765, 0.222),
    (0.257, 0.795, 0.21),
    (0.258, 0.804, 0.184),
]
# Subdivide the upper shell to carry the open pattern visible in B.
profiles = (
    profiles[:8]
    + [
        tuple(a + (b - a) * t / 4 for a, b in zip(start, end))
        for start, end in pairwise(profiles[8:11])
        for t in range(4)
    ]
    + profiles[10:]
)
rows = []
for i, (y, z, width) in enumerate(profiles):
    ring = []
    for side in (1, -1):
        for j in range(17) if side == 1 else range(16, -1, -1):
            t = j / 8 - 1
            bend = min(1, max(0, (z - 0.45) / 0.12))
            ring.append(
                bm.verts.new(
                    (
                        width * t,
                        y - 0.051 * bend * t * t - side * 0.008 * bend,
                        z + 0.018 * (1 - bend) * t * t + side * 0.008 * (1 - bend),
                    )
                )
            )
    rows.append(ring)
bm.faces.new(rows[0])
bm.faces.new(rows[-1][::-1])
for row, (a, b) in enumerate(pairwise(rows)):
    cut = set()
    if 8 <= row < 16:
        for k in range(2, 16):
            if (k + row) % 5 == 0:
                continue
            cut.update([k, 34 - k])
            holes = []
            for q in (
                [a[k - 1], a[k], b[k], b[k - 1]],
                [a[34 - k], a[33 - k], b[33 - k], b[34 - k]],
            ):
                center = sum((v.co for v in q), Vector()) / 4
                hole = [bm.verts.new(center + (v.co - center) * 0.48) for v in q]
                holes.append(hole)
                for i in range(4):
                    bm.faces.new((q[i - 1], q[i], hole[i], hole[i - 1])).smooth = True
            f, g = holes
            for i in range(4):
                bm.faces.new((f[i - 1], f[i], g[i], g[i - 1]))
    for k in range(len(a)):
        if k not in cut:
            bm.faces.new((a[k], a[k - 1], b[k - 1], b[k])).smooth = True
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
for side in (-1, 1):
    tube((side * 0.166, -0.165, 0.444), (side * 0.22, -0.21, 0.016), 0.012)
    tube((side * 0.166, 0.136, 0.434), (side * 0.22, 0.214, 0.016), 0.012)
    tube((side * 0.22, -0.21, 0.012), (side * 0.22, 0.214, 0.012), 0.012)
    tube((side * 0.166, -0.165, 0.438), (side * 0.166, 0.136, 0.434), 0.012)
tube((-0.166, 0.08, 0.425), (0.166, 0.08, 0.425), 0.012)
chair = save("KRAN_Parrish_RedShell")
bm.free()


def instance(data, x, y, angle):
    obj = bpy.data.objects.new(data.name, data)
    collection.objects.link(obj)
    obj.location = (x, y, 4.60)
    obj.rotation_euler.z = angle
    return obj


# Keep the desk opening clear and the cluster ends away from the stairs
# and staff partition. Test the original footprint before adding each group.
groups = [(9.35, 1.88), (12.5, 1.59), (15.65, 1.50), (18.8, 1.89)]
for x, y in groups:
    for j in range(-10, 11):
        for k in range(-10, 11):
            hit, p, _, _, o, _ = scene.ray_cast(
                deps, Vector((x + j * 0.1, y + k * 0.1, 6.35)), Vector((0, 0, -1))
            )
            assert hit and o == floor and abs(p.z - 4.60) < 0.001, (x, y, j, k, o)
for x, y in groups:
    instance(table, x, y, pi / 4)
    for j in range(4):
        a = pi / 4 + j * pi / 2
        instance(chair, x + 0.711 * cos(a), y + 0.711 * sin(a), a - pi / 2)
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
