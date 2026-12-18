"""Blender --python marriott_kitchen.py -- SOURCE.blend OUTPUT.blend.

CSO Marriott 05. Equipment profiles and dimensions are visual estimates.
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
    == "ee5dfd68e118934d4868801fecada33ec0771970deaa80e2653156d3f3f50fbe"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
room = bpy.data.objects["MRRT_Interior_DemoAuditorium"]
mesh = room.data
assert mesh.materials[9].name == "MRRT_Quartz_White"
origin = mesh.polygons[225].center.copy()
origin.z = 0
right = (mesh.vertices[301].co - mesh.vertices[300].co).normalized()
up = Vector((0, 0, 1))
front = up.cross(right)
cart = mesh.polygons[273].center.copy()
cart.z = 0
# Keep the faucet, cutting boards and front face. Recess the cabinet top
# to accept formed sink bowls and the projecting quartz countertop.
assert set(mesh.polygons[219].vertices) == set(range(300, 304))
for i in range(300, 304):
    mesh.vertices[i].co.z = 0.70
remove = set(range(304, 312)) | set(range(376, 436))
assert {p.index for p in mesh.polygons if remove.intersection(p.vertices)} == set(
    range(224, 230)
) | set(range(272, 312))
bm = bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index in remove], context="VERTS")
bm.to_mesh(mesh)
bm.clear()
assert not mesh.validate()

steel, chrome, black, white, gray = range(5)


def finish(vs, mat):
    for v in vs:
        for f in v.link_faces:
            f.material_index = mat


def box(x, y, z, w, d, h, mat=steel):
    vs = bmesh.ops.create_cube(
        bm, size=1, matrix=Matrix.Translation((x, y, z)) @ Matrix.Diagonal((w, d, h, 1))
    )["verts"]
    finish(vs, mat)


def rod(a, b, r, mat=steel, r2=None):
    a, b = Vector(a), Vector(b)
    axis = b - a
    vs = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=32,
        radius1=r,
        radius2=r if r2 is None else r2,
        depth=axis.length,
        matrix=Matrix.Translation((a + b) / 2)
        @ axis.to_track_quat("Z", "Y").to_matrix().to_4x4(),
    )["verts"]
    finish(vs, mat)
    for v in vs:
        for face in v.link_faces:
            if len(face.verts) == 4:
                face.smooth = True


def publish(name, anchor):
    bm.normal_update()
    assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
    assert all(f.calc_area() > 1e-10 for f in bm.faces)
    data = bpy.data.meshes.new(name)
    bm.to_mesh(data)
    bm.clear()
    for i in [8, 10, 3, 9, 12]:
        data.materials.append(mesh.materials[i])
    assert not data.validate()
    obj = bpy.data.objects.new(name, data)
    room.users_collection[0].objects.link(obj)
    obj.matrix_world = Matrix((right, front, up)).transposed().to_4x4()
    obj.location = anchor
    bevel = obj.modifiers.new("Edge highlights", "BEVEL")
    bevel.width = 0.0005
    bevel.segments = 2
    bevel.limit_method = "ANGLE"


# A steel return and an overhanging quartz edge on the audience side.
for z, h, w, d, mat in [
    (0.8, 0.20, 10.40, 1.15, white),
    (0.906, 0.012, 10.413, 1.165, steel),
    (0.928, 0.032, 10.50, 1.23, white),
]:
    left = 3.65 - w / 2
    end = 3.65 + w / 2
    box((left - 0.65) / 2, 0.04, z, -0.65 - left, d, h, mat)
    box((end + 0.65) / 2, 0.04, z, end - 0.65, d, h, mat)
    for side in [-1, 1]:
        span = d / 2 + side * 0.04 - 0.30
        box(0, side * (0.30 + span / 2), z, 1.30, span, h, mat)
# Each basin is a single closed shell. Rectangular rim transitions to
# rounded corners, sloping walls and a flat bottom with a drain.
for x in [-0.325, 0.325]:
    rings = []
    for w, d, r, z in [
        (0.325, 0.30, 0.004, 0.70),
        (0.325, 0.30, 0.004, 0.946),
        (0.298, 0.271, 0.066, 0.948),
        (0.288, 0.261, 0.06, 0.942),
        (0.268, 0.241, 0.056, 0.758),
        (0.254, 0.227, 0.053, 0.739),
        (0.238, 0.211, 0.05, 0.735),
    ]:
        ring = []
        for j, (sx, sy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
            for k in range(9):
                angle = (j + k / 8) * pi / 2
                a, b = cos(angle), sin(angle)
                pt = (x + sx * (w - r) + r * a, sy * (d - r) + r * b, z)
                ring.append(bm.verts.new(pt))
        rings.append(ring)
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    for j, (a, b) in enumerate(pairwise(rings)):
        for k in range(len(a)):
            f = bm.faces.new([a[k - 1], a[k], b[k], b[k - 1]])
            f.smooth = j >= 2
    rod((x, 0, 0.735), (x, 0, 0.739), 0.045, chrome)
    rod((x, 0, 0.739), (x, 0, 0.741), 0.032, black)
    for i in range(3):
        box(x, (i - 1) * 0.014, 0.742, 0.05, 0.003, 0.002, chrome)
rod((0, -0.37, 0.944), (0, -0.37, 0.974), 0.044, chrome)
publish("MRRT_Demo_Double_Sink", origin)

# The photo shows the mixer on a wheeled prep table with a low shelf.
box(0, 0, 0.896, 2.60, 0.9, 0.048)
box(0, 0, 0.246, 2.46, 0.78, 0.036)
box(0, -0.431, 0.965, 2.60, 0.036, 0.09)
for side in [-1, 1]:
    for end in [-1, 1]:
        x, y = side * 1.198, end * 0.36
        rod((x, y, 0.182), (x, y, 0.872), 0.026)
        rod((x - 0.024, y, 0.125), (x + 0.024, y, 0.125), 0.059, black)
        for s in [-1, 1]:
            box(x + s * 0.028, y, 0.158, 0.009, 0.039, 0.08)
        rod((x - 0.036, y, 0.125), (x + 0.036, y, 0.125), 0.016, chrome)
        box(x, y, 0.193, 0.065, 0.06, 0.012)
# Pedestal, rounded drive housing, attachment hub and exposed bowl arms.
box(0, -0.126, 0.951, 0.394, 0.205, 0.062, gray)
for side in [-1, 1]:
    box(side * 0.169, 0.078, 0.945, 0.056, 0.29, 0.05, gray)
    rod((side * 0.169, 0.22, 0.920), (side * 0.169, 0.22, 0.97), 0.028, gray)
rod((0, -0.138, 0.97), (0, -0.138, 1.49), 0.122, gray, 0.09)
rod((0, -0.135, 1.18), (0, -0.135, 1.27), 0.129, steel)
for side in [-1, 1]:
    rod((side * 0.07, -0.11, 1.224), (side * 0.18, 0.018, 1.224), 0.022)
    rod((side * 0.18, 0.018, 1.224), (side * 0.18, 0.154, 1.224), 0.022)
    rod((side * 0.18, 0.154, 1.215), (side * 0.18, 0.154, 1.252), 0.012, chrome)
rod((0, -0.24, 1.549), (0, 0.176, 1.549), 0.122, gray)
rod((0, -0.24, 1.549), (0, -0.266, 1.549), 0.122, gray, 0.093)
rod((0, 0.176, 1.549), (0, 0.219, 1.549), 0.122, gray, 0.093)
rod((0, 0.219, 1.549), (0, 0.275, 1.549), 0.049, chrome)
rod((0, 0.275, 1.549), (0, 0.278, 1.549), 0.033, black)
rod((0, 0.12, 1.474), (0, 0.12, 1.42), 0.099)
rod((0, 0.12, 1.42), (0, 0.12, 1.395), 0.107, chrome)
rod((0, 0.12, 1.395), (0, 0.12, 1.366), 0.079, steel)
rod((0, 0.12, 1.366), (0, 0.12, 1.31), 0.014, black)
for i in range(5):
    y = -0.174 + 0.024 * i
    rod((-0.122, y, 1.549), (-0.125, y, 1.549), 0.008, black)
rod((0.077, -0.146, 1.39), (0.164, -0.065, 1.456), 0.009, chrome)
rod((0.164, -0.065, 1.456), (0.20, -0.03, 1.486), 0.017, black)
publish("MRRT_Demo_Mixer_Cart", cart)
bm.free()
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
