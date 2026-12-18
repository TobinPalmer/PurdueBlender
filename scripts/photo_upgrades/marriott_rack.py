"""Blender --python marriott_rack.py -- SOURCE.blend OUTPUT.blend.

CSO Marriott 05. Approximate the lidded countertop unit and open rack
between the mixer cart and the cooktop. Dimensions are visual estimates.
"""

import hashlib
import sys
from pathlib import Path
from math import radians, cos, sin
import bpy
import bmesh
from mathutils import Matrix, Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "726f79b723072ff84a7c9629efc74b69863948520ae3e25bfd7d77f90cb92c54"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
room = bpy.data.objects["MRRT_Interior_DemoAuditorium"]
mesh = room.data
face = mesh.polygons[249]
assert face.material_index == 8 and face.normal.y > 0.99
up = Vector((0, 0, 1))
front = face.normal.copy()
right = front.cross(up)
origin = mesh.polygons[247].center.copy() - 2.4 * right
origin.z = 0
bm = bmesh.new()
steel, chrome, dark, pale, screen = range(5)


def mark(vs, mat):
    for v in vs:
        for f in v.link_faces:
            f.material_index = mat


def box(x, y, z, w, d, h, mat=steel, angle=0):
    vs = bmesh.ops.create_cube(
        bm,
        size=1,
        matrix=Matrix.Translation((x, y, z))
        @ Matrix.Rotation(angle, 4, "X")
        @ Matrix.Diagonal((w, d, h, 1)),
    )["verts"]
    mark(vs, mat)


def bar(a, b, r=0.006, mat=chrome):
    a, b = Vector(a), Vector(b)
    v = b - a
    vs = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=16,
        radius1=r,
        radius2=r,
        depth=v.length,
        matrix=Matrix.Translation((a + b) / 2)
        @ v.to_track_quat("Z", "Y").to_matrix().to_4x4(),
    )["verts"]
    mark(vs, mat)


# Adjustable feet and a two-level open stainless stand.
for x in (-0.66, 0.66):
    for y in (-0.35, 0.35):
        bar((x, y, 0.06), (x, y, 0.09), 0.029, dark)
        box(x, y, 0.483, 0.036, 0.036, 0.786)
for z in (0.22, 0.545, 0.898):
    box(0, 0, z, 1.41, 0.816, 0.044)
for x in (-0.683, 0.683):
    box(x, 0, 0.549, 0.044, 0.816, 0.654)
box(0, -0.388, 0.549, 1.322, 0.04, 0.654, dark)

# Open bowl, flat perimeter flange and tilted cover with tubular handle.
cx = -0.265
for x in (cx - 0.307, cx + 0.307):
    for y in (-0.244, 0.244):
        bar((x, y, 0.92), (x, y, 0.944), 0.022, dark)
box(cx, 0, 1.056, 0.72, 0.612, 0.224)
box(cx, 0, 1.171, 0.66, 0.55, 0.006, dark)
for x in (cx - 0.346, cx + 0.346):
    box(x, 0, 1.18, 0.028, 0.612, 0.024)
for y in (-0.291, 0.291):
    box(cx, y, 1.18, 0.664, 0.03, 0.024)
box(cx, 0.312, 1.052, 0.568, 0.012, 0.144, screen)
for x in (cx - 0.207, cx + 0.207):
    bar((x, 0.318, 1.053), (x, 0.345, 1.053), 0.032, dark)
    box(x, 0.346, 1.067, 0.004, 0.002, 0.024, pale)
box(cx, 0.32, 1.06, 0.155, 0.004, 0.048, pale)
for j in range(7):
    box(cx - 0.24 + 0.08 * j, 0.307, 0.968, 0.051, 0.003, 0.008, dark)
bar((cx - 0.345, -0.27, 1.21), (cx + 0.345, -0.27, 1.21), 0.018)
angle = radians(53)


def lid(x, d, h=0):
    return Vector(
        (
            cx + x,
            -0.27 + cos(angle) * d - sin(angle) * h,
            1.21 + sin(angle) * d + cos(angle) * h,
        )
    )


box(*lid(0, 0.273), 0.677, 0.546, 0.02, pale, angle)
for x in (-0.339, 0.339):
    box(*lid(x, 0.273), 0.012, 0.546, 0.033, chrome, angle)
for x in (-0.112, 0.112):
    bar(lid(x, 0.458, -0.01), lid(x, 0.458, -0.067), 0.009)
bar(lid(-0.12, 0.458, -0.067), lid(0.12, 0.458, -0.067), 0.012, dark)

# Open wire guides on two sides with an unobstructed front.
for x in (0.19, 0.615):
    for y in (-0.302, 0.235):
        bar((x, y, 0.92), (x, y, 1.60), 0.011)
    for j in range(10):
        z = 0.987 + j * 0.067
        bar((x, -0.302, z), (x, 0.235, z), 0.006)
        off = 0.035 if x < 0.4 else -0.035
        bar((x + off, -0.302, z), (x + off, 0.235, z), 0.005)
        for y in (-0.302, 0.235):
            bar((x, y, z), (x + off, y, z), 0.005)
for z in (0.952, 1.59):
    bar((0.19, -0.302, z), (0.615, -0.302, z), 0.009)

bm.normal_update()
assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
assert all(f.calc_area() > 1e-9 for f in bm.faces)
data = bpy.data.meshes.new("MRRT_Demo_Countertop_Station")
bm.to_mesh(data)
bm.free()
assert not data.validate()
for i in (8, 10, 3, 6, 5):
    data.materials.append(mesh.materials[i])
obj = bpy.data.objects.new(data.name, data)
room.users_collection[0].objects.link(obj)
obj.matrix_world = Matrix((right, front, up)).transposed().to_4x4()
obj.location = origin
mod = obj.modifiers.new("Eased edges", "BEVEL")
mod.width = 0.0007
mod.segments = 2
mod.limit_method = "ANGLE"
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
