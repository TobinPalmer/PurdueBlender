"""Blender --python university_hall_classroom.py -- SOURCE.blend OUTPUT.blend.

University Hall teaching room, MSKTD v110. Curvature, console fittings
and dimensions are estimates. Keep desk positions and caster footprints.
"""

import sys
import hashlib
from pathlib import Path
import bmesh
import bpy
from mathutils import Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "3334abfd40ebc35dd1566ea4e2f8e57d6c5876b30794a7a4a807ac0f6bcd6d26"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
iron = bpy.data.objects["Int_Ironwork"]
chairs = bpy.data.objects["Int_Furniture"]
top = bpy.data.objects["Int_FurnitureWood"].data
desk = top.polygons[1071]
origin = desk.center.copy()
u = (top.vertices[desk.vertices[1]].co - top.vertices[desk.vertices[0]].co).normalized()
up = Vector((0, 0, 1))
v = up.cross(u)
assert abs(origin.z - 3.708) < 0.001 and u.x > 0.99
centers = [
    chairs.data.polygons[i].center.copy() - 0.02 * v for i in range(1382, 1563, 12)
]
assert len(centers) == 16 and all(
    abs(c.z - 3.418) < 0.001 and -7 < c.x < 0 for c in centers
)


def strip_boxes(obj, expected):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    remove = set()
    for face in bm.faces:
        if face.normal.z < 0.99:
            continue
        p = face.calc_center_median()
        if not any(
            abs(p.z - z) < 0.001
            for z in ((3.638,) if obj == chairs else (3.648, 3.658))
        ):
            continue
        if not any((p - c).xy.length < 0.24 for c in centers):
            continue
        vs = {
            vtx for corner in face.verts for e in corner.link_edges for vtx in e.verts
        }
        assert len(vs) == 8 and all(len(x.link_edges) == 3 for x in vs)
        remove.update(vs)
    assert len(remove) == expected * 8, len(remove)
    bmesh.ops.delete(bm, geom=list(remove), context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()
    assert not obj.data.validate()


strip_boxes(chairs, 16)
strip_boxes(iron, 48)
bm = bmesh.new()
# Sweep a concave section through a rounded, slightly reclined back.
for center in centers:
    rings = []
    for z, width in (
        (-0.237, 0.145),
        (-0.227, 0.185),
        (-0.198, 0.212),
        (-0.145, 0.221),
        (0.09, 0.231),
        (0.156, 0.223),
        (0.193, 0.203),
        (0.211, 0.169),
        (0.218, 0.118),
    ):
        ring = []
        for side in (-1, 1):
            for j in range(-6, 7) if side == -1 else range(6, -7, -1):
                t = j / 6
                ring.append(
                    bm.verts.new(
                        center
                        + u * (width * t)
                        + v * (0.105 * z - 0.051 * t * t + side * 0.018)
                        + up * z
                    )
                )
        rings.append(ring)
    faces = [bm.faces.new(rings[0]), bm.faces.new(rings[-1])]
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)):
            faces.append(bm.faces.new((a[i - 1], a[i], b[i], b[i - 1])))
    for face in faces:
        face.smooth = True


def box(x, y, z, w, d, h, slot):
    verts = bmesh.ops.create_cube(bm, size=1)["verts"]
    for vertex in verts:
        a, b, c = vertex.co
        vertex.co = origin + u * (x + a * w) + v * (y + b * d) + up * (z + c * h)
        for f in vertex.link_faces:
            f.material_index = slot
    return verts


# Slide-out control tray, two brackets, secondary screen and vented rack.
box(-0.69, 0, -0.061, 0.32, 0.52, 0.028, 1)
for y in (-0.19, 0.19):
    box(-0.595, y, -0.101, 0.26, 0.027, 0.05, 0)
box(-0.69, 0, -0.032, 0.205, 0.19, 0.03, 0)
box(-0.69, 0, 0.042, 0.038, 0.038, 0.13, 1)
for vert in box(-0.69, 0.005, 0.159, 0.267, 0.036, 0.167, 0):
    vert.co += v * ((vert.co.z - origin.z - 0.159) * 0.47)
for vert in box(-0.69, -0.016, 0.159, 0.239, 0.009, 0.137, 2):
    vert.co += v * ((vert.co.z - origin.z - 0.159) * 0.47)
box(0, 0.362, -0.224, 0.89, 0.03, 0.256, 1)
for i in range(6):
    box(0, 0.38, -0.14 - 0.032 * i, 0.78, 0.012, 0.012, 0)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bm.normal_update()
edges = [e for e in bm.edges if e.calc_face_angle(0) > 0.8]
bmesh.ops.bevel(bm, geom=edges, offset=0.003, segments=2, affect="EDGES")
bm.normal_update()
assert all(e.is_manifold for e in bm.edges)
mesh = bpy.data.meshes.new("Int_ClassroomShellsAndControls")
bm.to_mesh(mesh)
bm.free()
assert not mesh.validate()
for obj in (iron, bpy.data.objects["Int_Stainless"], bpy.data.objects["Int_Screens"]):
    mesh.materials.append(obj.data.materials[0])
chairs.users_collection[0].objects.link(bpy.data.objects.new(mesh.name, mesh))
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
