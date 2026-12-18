"""Rebuild the south entrance head using Purdue English's oblique photograph."""
from pathlib import Path
import hashlib
import sys

import bmesh
import bpy
from mathutils import Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert hashlib.sha256(src.read_bytes()).hexdigest() == (
    '5be3f0cc2b3706f06633d30ab7b67a270553b405b78d9ffb3e6993bc737c22ee'
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
portico = bpy.data.objects['SC_South_Main_Portico']
mesh = portico.data
assert mesh.users == 1
origin = mesh.polygons[266].center.copy()
origin.z = 0
right = (mesh.vertices[1].co - mesh.vertices[0].co).normalized()
up = Vector((0, 0, 1))
back = up.cross(right)
assert right.x > .99
old = mesh.polygons[236:302]
ids = {i for p in old for i in p.vertices}
assert len(ids) == 264 and {p.material_index for p in old} == {0, 1}
assert not any(i in ids for p in mesh.polygons if not 236 <= p.index < 302 for i in p.vertices)
bm = bmesh.new()
bm.from_mesh(mesh)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.verts[i] for i in ids], context='VERTS')
bm.to_mesh(mesh)
bm.clear()
assert not mesh.validate()


def head(x):
    # Circular segment fitted to the jamb span. Rise and crown are estimates.
    return (4.3**2 - x*x)**.5


def strip(left, right_edge, front, rear, bottom, top, slot, cuts):
    loops = []
    for j in range(cuts + 1):
        x = left + (right_edge - left) * j / cuts
        lo, hi = bottom(x), top(x)
        assert hi > lo
        loops.append([bm.verts.new(origin + right*x + back*y + up*z)
                      for y, z in ((front, lo), (rear, lo), (rear, hi), (front, hi))])
    faces = [bm.faces.new(loops[0][::-1]), bm.faces.new(loops[-1])]
    for a, b in zip(loops, loops[1:]):
        for k in range(4):
            faces.append(bm.faces.new((a[k-1], a[k], b[k], b[k-1])))
    for face in faces:
        face.material_index = slot


# The stone tops step down toward the sides. Recess brick behind the raised key.
for i in range(-5, 6):
    left, end = (i-.5)*.30, (i+.5)*.30
    level = (4.75, 4.67, 4.66, 4.58, 4.48, 4.38)[abs(i)]
    strip(left, end, -.036 if i == 0 else 0, .405, head,
          lambda x: level, abs(i) % 2, 8)
    if i:
        strip(left, end, .044, .40, lambda x: level, lambda x: 4.75, 2, 1)
strip(-1.65, 1.65, .405, .474, lambda x: head(x)-.073, head, 3, 88)
bm.normal_update()
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
assert all(f.calc_area() > 1e-8 for f in bm.faces)
uv = bm.loops.layers.uv.new('UVMap')
for face in bm.faces:
    u = right if abs(face.normal.dot(right)) < .9 else back
    v = up if abs(face.normal.z) < .9 else back
    for loop in face.loops:
        loop[uv].uv = (loop.vert.co.dot(u), loop.vert.co.dot(v))
arch = bpy.data.meshes.new('SC_South_Arch')
bm.to_mesh(arch)
bm.free()
for mat in (mesh.materials[0], mesh.materials[1], bpy.data.materials['SC_Brick_1917'], mesh.materials[3]):
    arch.materials.append(mat)
assert not arch.validate()
obj = bpy.data.objects.new(arch.name, arch)
portico.users_collection[0].objects.link(obj)
bevel = obj.modifiers.new('Stone edges', 'BEVEL')
bevel.width = .0015
bevel.segments = 2
bevel.limit_method = 'ANGLE'
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
