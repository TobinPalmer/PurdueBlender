"""Blender --python push_lobby_landings.py -- SOURCE.blend OUTPUT.blend.

Repair measured gaps in the modeled lobby. This does not establish the
actual building layout, accessible route or slope.
"""

import hashlib
import sys
from math import radians
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "a8fa7a333eb64cd43f9b7d94ca582c73b2fca5fc068392e31cc9d0657b094220"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
core = bpy.data.objects["PUSH_Interior_Core"]
mesh = core.data
origin = Vector((-205.407503363, 330.613891019, 0))
rot = Matrix.Rotation(radians(-50.6569950969), 3, "Z")


def local(v):
    return rot.transposed() @ (core.matrix_world @ v.co - origin)


def place(v, p):
    v.co = core.matrix_world.inverted() @ (origin + rot @ Vector(p))


# Close the 20 mm break at the lab end of the corridor.
for i in (1, 2, 5, 6):
    v = mesh.vertices[i]
    p = local(v)
    assert abs(p.x - 28.39) < 0.0001
    p.x = 28.41
    place(v, p)
# The sloping surface is a single sheet. Align its lower edge to the lobby.
for i in [4938, 4939]:
    v = mesh.vertices[i]
    p = local(v)
    assert abs(p.z - 0.564) < 0.0001
    p.z = 0.56
    place(v, p)
# Seat the stairs and the two side walls on the existing terrazzo.
for i in [3475, 3487, 3499, 3511, 3523, 3620, 3626, 3632]:
    for j in mesh.polygons[i].vertices:
        v = mesh.vertices[j]
        p = local(v)
        assert 0.563 < p.z < 0.585
        p.z = 0.56
        place(v, p)
bm = bmesh.new()
bm.from_mesh(mesh)
original = list(bm.verts)
# Continue the corridor edge only along the lobby, leaving the rest of
# the building untouched. Match the top and underside of the corridor.
for v in bmesh.ops.create_cube(bm, size=1)["verts"]:
    x, y, z = v.co
    place(v, (25.545 + x * 16.85, 6.295 + y * 0.03, 1.284 + z * 0.232))
    for face in v.link_faces:
        face.material_index = 0

# The twelve post ends previously either penetrated the treads or stopped
# above them. Mount flanges follow the existing slope at both rail lines.
assert mesh.materials[6].name == "PUSH_Stainless_Steel"
for first in [3541, 3583, 3716, 3758]:
    for k in range(3):
        indices = mesh.polygons[first + 12 * k].vertices
        assert len(indices) == 10
        center = sum((local(mesh.vertices[i]) for i in indices), Vector()) / 10
        x, y = center.xy
        slope = 0 if first < 3700 else -0.84 / 1.99
        z = [0.728, 1.064, 1.40][k] if not slope else 0.56 + slope * (y - 8.30)
        for i in indices:
            v = original[i]
            p = local(v)
            p.z = z + (p.y - y) * slope + 0.037
            place(v, p)
        for radius, lower, upper in [(0.045, 0, 0.009), (0.028, 0.009, 0.037)]:
            vs = bmesh.ops.create_cone(
                bm,
                cap_ends=True,
                segments=24,
                radius1=radius,
                radius2=radius,
                depth=upper - lower,
            )["verts"]
            for v in vs:
                a, b, c = v.co
                place(v, (x + a, y + b, z + b * slope + c + (upper + lower) * 0.5))
                for face in v.link_faces:
                    face.material_index = 6
bm.normal_update()
bm.to_mesh(mesh)
bm.free()
assert not mesh.validate()
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
