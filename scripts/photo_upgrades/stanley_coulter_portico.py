"""Blender --python stanley_coulter_portico.py -- SOURCE.blend OUTPUT.blend.

Purdue English front view. The masonry and capital profiles are visual estimates.
"""

import hashlib
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "602a3aab22d0611f529a990e488fa58fa652ad74d833a58cd96db94d87327872"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
portico = bpy.data.objects["SC_South_Main_Portico"]
mesh = portico.data
# Use the existing rotated facade plane as a datum.
origin = (
    mesh.vertices[0].co
    + mesh.vertices[1].co
    + mesh.vertices[24].co
    + mesh.vertices[25].co
) / 4
origin.z = 0
right = (mesh.vertices[1].co - mesh.vertices[0].co).normalized()
up = Vector((0, 0, 1))
back = up.cross(right)


def xyz(x, y, z):
    return origin + x * right + y * back + z * up


# Re-seat the two sconces on the brick field inside the stone outline.
for first, side in [(716, -1), (728, 1)]:
    faces = mesh.polygons[first : first + 12]
    assert {p.material_index for p in faces} == {2, 7}
    vertices = {i for p in faces for i in p.vertices}
    assert len(vertices) == 48
    for i in vertices:
        mesh.vertices[i].co -= side * 0.39 * right + 0.225 * back

# Replace the six outer backing blocks, retaining the plaque and lintel.
assert all(p.material_index == 0 and len(p.vertices) == 4 for p in mesh.polygons[:36])
assert all(i >= 144 for p in mesh.polygons[36:] for i in p.vertices)
bm = bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.delete(bm, geom=bm.verts[:144], context="VERTS")
bm.to_mesh(mesh)
bm.free()
bm = bmesh.new()


def block(x, y, z, w, d, h, material=0):
    vs = bmesh.ops.create_cube(bm, size=1)["verts"]
    for v in vs:
        a, b, c = v.co
        v.co = xyz(x + w * a, y + d * b, z + h * c)
        for face in v.link_faces:
            face.material_index = material


# A narrow stone outline, two inset corner stones and a brick field.
block(0, 0.14, 6.015, 6.6, 0.28, 0.63, 1)
block(0, 0.117, 6.365, 6.76, 0.33, 0.07)
for side in (-1, 1):
    block(side * 2.85, 0.14, 2.76, 0.90, 0.28, 5.88, 1)
    block(side * 3.34, 0.117, 3.075, 0.08, 0.33, 6.51)
    block(side * 3, -0.023, 6.025, 0.46, 0.05, 0.46)
    block(side * 3.0, -0.024, 1.46, 0.47, 0.052, 0.46)
    # Neck ring, flared lip and stepped square abacus on each column.
    center = xyz(side * 1.78, 0.11, 0)
    for low, high, r1, r2 in [
        (4.744, 4.775, 0.219, 0.236),
        (4.775, 4.805, 0.236, 0.236),
        (4.88, 4.919, 0.25, 0.285),
        (4.919, 4.944, 0.285, 0.285),
    ]:
        vs = bmesh.ops.create_cone(
            bm, cap_ends=True, segments=48, radius1=r1, radius2=r2, depth=high - low
        )["verts"]
        for v in vs:
            v.co += center + up * ((low + high) / 2)
    block(side * 1.78, 0.11, 5.044, 0.634, 0.634, 0.038)
    block(side * 1.78, 0.11, 5.081, 0.668, 0.668, 0.036)

bm.normal_update()
assert all(e.is_manifold for e in bm.edges)
uv = bm.loops.layers.uv.new("UVMap")
for face in bm.faces:
    u = right if abs(face.normal.dot(right)) < 0.9 else back
    v = up if abs(face.normal.z) < 0.9 else back
    for loop in face.loops:
        p = loop.vert.co
        loop[uv].uv = (p.dot(u), p.dot(v))
detail = bpy.data.meshes.new("SC_Portico_Masonry")
bm.to_mesh(detail)
bm.free()
detail.materials.append(mesh.materials[0])
detail.materials.append(bpy.data.materials["SC_Brick_1917"])
assert not detail.validate() and not mesh.validate()
obj = bpy.data.objects.new(detail.name, detail)
portico.users_collection[0].objects.link(obj)
mod = obj.modifiers.new("Stone arrises", "BEVEL")
mod.width = 0.004
mod.segments = 2
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
