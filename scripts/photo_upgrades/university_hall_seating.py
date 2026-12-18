"""University Hall MSKTD v110. Fit upholstered pads, tubular backs and rolling bases.

Keep the existing shell, post, spoke count and desk positions. Radii, hardware
and the hidden underside are estimates from the visible classroom seating.
"""

import hashlib
import sys
from itertools import pairwise
from math import cos, sin, tau
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "38ce94c4cc0bb406a59bb2358db512e361ae14ed729e6c647a5c08f548fe4ff0"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
fabric = bpy.data.objects["Int_Furniture"]
iron = bpy.data.objects["Int_Ironwork"]
steel = bpy.data.objects["Int_Stainless"]
up = Vector((0, 0, 1))
pads = [fabric.data.polygons[1380 + 6 * i] for i in range(16)]
centers = [p.center.copy() for p in pads]
assert all(
    abs(p.area - 0.216) < 0.0001 and abs(p.center.z - 3.188) < 0.0001 for p in pads
)
a, b = pads[0].vertices[:2]
u = (fabric.data.vertices[a].co - fabric.data.vertices[b].co).normalized()
v = up.cross(u)
assert u.x > 0.99
posts = [29505 + 174 * i for i in range(16)]
wheels = []
for c, index in zip(centers, posts):
    hub = iron.data.polygons[index].center
    assert (hub - c).xy.length < 0.006
    for j in range(1, 6):
        p = iron.data.polygons[index + 18 * j].center.copy()
        assert abs(p.z - 2.753) < 0.0001 and abs((p - hub).xy.length - 0.28) < 0.001
        wheels.append((p, Vector((p.x - hub.x, p.y - hub.y, 0)).normalized()))


def remove_parts(obj, indices, count):
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    mesh.faces.ensure_lookup_table()
    selected = set()
    for i in indices:
        stack = list(mesh.faces[i].verts)
        while stack:
            vertex = stack.pop()
            if vertex not in selected:
                selected.add(vertex)
                stack.extend(e.other_vert(vertex) for e in vertex.link_edges)
    assert len(selected) == count, len(selected)
    bmesh.ops.delete(mesh, geom=list(selected), context="VERTS")
    mesh.to_mesh(obj.data)
    mesh.free()
    assert not obj.data.validate()


remove_parts(fabric, [p.index for p in pads], 16 * 8)
remove_parts(
    iron,
    [i + j for i in posts for j in (18, 36, 54, 72, 90, 95, 101, 107, 113)],
    16 * (5 * 20 + 4 * 8),
)
bm = bmesh.new()


def loft(sections, slot):
    rings = [[bm.verts.new(p) for p in row] for row in sections]
    for ring in (rings[0], rings[-1]):
        bm.faces.new(ring).material_index = slot
    for first, second in pairwise(rings):
        for i in range(len(first)):
            face = bm.faces.new((first[i - 1], first[i], second[i], second[i - 1]))
            face.material_index = slot
            face.smooth = True


def tube(path, radius, slot):
    rings = []
    for i, p in enumerate(path):
        tangent = (path[min(i + 1, len(path) - 1)] - path[max(0, i - 1)]).normalized()
        side = tangent.cross(u).normalized()
        axis = side.cross(tangent)
        rings.append(
            [
                p + radius * (axis * cos(tau * j / 12) + side * sin(tau * j / 12))
                for j in range(12)
            ]
        )
    loft(rings, slot)


for c in centers:
    # Broad front corners and a rolled top edge with a shallow seat dish.
    rings = []
    for z, w, d, r in [
        (-0.06, 0.213, 0.192, 0.045),
        (-0.054, 0.23, 0.208, 0.056),
        (-0.04, 0.24, 0.218, 0.067),
        (-0.015, 0.24, 0.218, 0.067),
        (-0.003, 0.231, 0.21, 0.062),
        (0.003, 0.21, 0.188, 0.055),
        (-0.003, 0.145, 0.122, 0.047),
    ]:
        ring = []
        for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for j in range(6):
                angle = tau * (k + j / 5) / 4
                ring.append(
                    c
                    + u * (sx * (w - r) + r * cos(angle))
                    + v * (sy * (d - r) + r * sin(angle))
                    + up * z
                )
        rings.append(ring)
    loft(rings, 0)
    for sign in (-1, 1):
        path = [
            c + u * (sign * 0.191) + v * y + up * z
            for y, z in (
                (-0.145, -0.05),
                (0.126, -0.05),
                (0.166, -0.043),
                (0.194, -0.019),
                (0.204, 0.017),
                (0.207, 0.094),
                (0.212, 0.19),
                (0.218, 0.263),
            )
        ]
        tube(path, 0.013, 2)
        tube([path[-2], path[-1] + up * 0.003], 0.016, 1)

for p, radial in wheels:
    axle = up.cross(radial)
    pivot = p - up * 0.033
    # Axle height 22 mm over the carpet. Each tire touches z=2.698.
    for sign in (-1, 1):
        loft(
            [
                [
                    pivot
                    + axle * (sign * x)
                    + radius * (up * cos(tau * j / 16) + radial * sin(tau * j / 16))
                    for j in range(16)
                ]
                for x, radius in (
                    (0.006, 0.019),
                    (0.008, 0.022),
                    (0.019, 0.022),
                    (0.022, 0.019),
                )
            ],
            1,
        )
    loft(
        [
            [
                pivot
                + axle * x
                + 0.009 * (up * cos(tau * j / 12) + radial * sin(tau * j / 12))
                for j in range(12)
            ]
            for x in (-0.023, 0.023)
        ],
        2,
    )
    tube([pivot, p + up * 0.008], 0.006, 2)
    tube([p - up * 0.010, p + up * 0.005], 0.013, 1)

bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bm.normal_update()
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
assert all(f.calc_area() > 1e-9 for f in bm.faces)
mesh = bpy.data.meshes.new("Int_ClassroomPadsAndCasters")
bm.to_mesh(mesh)
bm.free()
assert not mesh.validate()
for obj in (fabric, iron, steel):
    mesh.materials.append(obj.data.materials[0])
# The reference upholstery is nearly as dark as the shell. Isolate it from
# the shared lounge fabric and retain its roughness and shader settings.
pad = mesh.materials[0].copy()
pad.name = "UH_Classroom_CharcoalUpholstery"
pad.diffuse_color = (0.029, 0.035, 0.047, 1.0)
pad.node_tree.nodes["Principled BSDF"].inputs[
    "Base Color"
].default_value = pad.diffuse_color
mesh.materials[0] = pad
fabric.users_collection[0].objects.link(bpy.data.objects.new(mesh.name, mesh))
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
