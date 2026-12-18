"""Model a display-only instrument rack from the G014 high-bay photograph.

The enclosure count, paint, cable paths and projection are visual estimates.
The existing frame fixes the mounting height and width of the end bay.
"""

import hashlib
import sys
from math import cos, radians, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "155f34b32cd2380176ae682bd7dd805f67fad04ad25d136f42ca2468fab288d0"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
rig = bpy.data.objects["FRNY_SP_Unit_Ops_Rig"]
m = rig.data
origin = m.vertices[0].co.copy()
origin.z = 0
up = Vector((0, 0, 1))
across = (m.vertices[1].co - origin).xy.normalized().to_3d()
forward = up.cross(across)
assert abs(m.polygons[908].center.z - 0.95) < 0.0001
bm = bmesh.new()
angle = radians(21)
out = Vector((0, cos(angle), -sin(angle)))
face = Vector((0, sin(angle), cos(angle)))
xaxis = Vector((1, 0, 0))
tilt = Matrix((xaxis, out, face)).transposed()
anchor = Vector((9.9, 14.754, 1.052))


def slab(c, size, slot, rot=None):
    points = bmesh.ops.create_cube(bm, size=1)["verts"]
    for v in points:
        p = Vector(a * b for a, b in zip(v.co, size))
        v.co = Vector(c) + (rot @ p if rot is not None else p)
        for f in v.link_faces:
            f.material_index = slot


def cylinder(start, end, r, slot):
    axis = end - start
    verts = bmesh.ops.create_cone(
        bm, cap_ends=True, segments=24, radius1=r, radius2=r, depth=axis.length
    )["verts"]
    rotation = up.rotation_difference(axis.normalized())
    for v in verts:
        v.co = rotation @ v.co + (start + end) / 2
        for f in v.link_faces:
            f.material_index = slot


# Two clamped triangular supports behind a sloping pale face.
for x in (9.35, 10.45):
    slab((x, 14.748, 0.934), (0.064, 0.054, 0.224), 2)
    slab((x, 14.955, 0.946), (0.052, 0.443, 0.038), 2, tilt)
    a = Vector((x, 14.753, 0.83))
    b = Vector((x, 15.121, 0.881))
    cylinder(a, b, 0.017, 2)
slab(anchor + out * 0.22, (1.34, 0.46, 0.035), 2, tilt)
slab(anchor + out * 0.22 + face * 0.022, (1.316, 0.438, 0.012), 5, tilt)
for i in range(4):
    c = anchor + xaxis * ((i - 1.5) * 0.316) + out * 0.202 + face * 0.028
    slab(c + face * 0.048, (0.182, 0.174, 0.096), 11, tilt)
    slab(c + face * 0.102, (0.19, 0.18, 0.014), 10, tilt)
    cylinder(c + face * 0.108, c + face * 0.127, 0.066, 7)
    cylinder(c + face * 0.127, c + face * 0.13, 0.052, 8)
    cylinder(c + face * 0.13, c + face * 0.132, 0.044, 7)
    for sign in (-1, 1):
        p = c + xaxis * (sign * 0.066) + out * 0.064
        cylinder(p + face * 0.108, p + face * 0.114, 0.006, 3)
    p = c + out * 0.113
    slab(p + face * 0.012, (0.09, 0.032, 0.024), 1, tilt)
    cylinder(p + face * 0.024, p + face * 0.042, 0.012, 7)
    # Short flexible leads loop behind the instruments into the support rail.
    a = c - out * 0.082 + face * 0.052
    b = a - out * 0.135 + face * 0.036
    e = Vector((a.x + 0.08, 14.709, 0.965))
    mid = Vector((a.x + 0.08, 14.633, 1.145))
    last = a
    for j in range(12):
        t = (j + 1) / 12
        p = (
            (1 - t) ** 3 * a
            + 3 * t * (1 - t) ** 2 * b
            + 3 * t * t * (1 - t) * mid
            + t**3 * e
        )
        cylinder(last, p, 0.004, 7)
        last = p
bm.normal_update()
edges = [e for e in bm.edges if e.calc_face_angle(0) > 1.4 and e.calc_length() > 0.025]
bmesh.ops.bevel(
    bm, geom=edges, offset=0.002, segments=2, affect="EDGES", clamp_overlap=True
)
bm.normal_update()
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
assert min(f.calc_area() for f in bm.faces) > 1e-10
mesh = bpy.data.meshes.new("FRNY_G014_InstrumentPanel")
bm.to_mesh(mesh)
bm.free()
assert not mesh.validate()
for mat in m.materials:
    mesh.materials.append(mat)
panel = bpy.data.objects.new(mesh.name, mesh)
rig.users_collection[0].objects.link(panel)
panel.matrix_world = Matrix((across, forward, up)).transposed().to_4x4()
panel.location = origin
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
