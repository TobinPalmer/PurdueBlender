"""PUSH southwest loading canopy, based on the layered edge in photo C."""
from pathlib import Path
import hashlib
import sys

import bmesh
import bpy
from mathutils import Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert hashlib.sha256(src.read_bytes()).hexdigest() == (
    'fadc5d51bbd14fe9603f92fa8c4ab884ab040d89a7089c8623732a738a183cb8'
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
shell = bpy.data.objects['PUSH_Exterior_Shell']
m = shell.data
top = m.polygons[21530]
assert top.material_index == 2 and abs(top.area - 29.55) < .02
a, b, c, d = [m.vertices[i].co.copy() for i in top.vertices]
x, y = (b-a).normalized(), (d-a).normalized()
w, length = (b-a).length, (d-a).length
up = Vector((0, 0, 1))
assert x.cross(y).z > .999
old = {v for p in m.polygons[21529:21535] for v in p.vertices}
assert len(old) == 8
assert not any(v in old for p in m.polygons if not 21529 <= p.index < 21535 for v in p.vertices)
bm = bmesh.new()
bm.from_mesh(m)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index in old], context='VERTS')
bm.to_mesh(m)
bm.clear()
assert not m.validate()

# Seat both ends 2 mm into the walls across the existing 6 and 10 mm gaps.
w += .008
length += .012
# The short and long exposed edges share a pale lip over a recessed joint.
rings = []
for inset, height in ((.058, -.34), (.058, -.316), (.012, -.289),
                      (.012, -.177), (.038, -.166), (.038, -.122),
                      (-.023, -.111), (-.023, -.022), (0, 0)):
    rings.append([bm.verts.new(a + u*x + v*y + height*up)
                  for u, v in ((inset, inset), (w, inset), (w, length), (inset, length))])
bm.faces.new(rings[0][::-1])
bm.faces.new(rings[-1]).material_index = 2
for j, (lower, upper) in enumerate(zip(rings, rings[1:])):
    for k in range(4):
        f = bm.faces.new((lower[k-1], lower[k], upper[k], upper[k-1]))
        if j == 4 and k in (0, 1):
            f.material_index = 1
bm.normal_update()
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
assert bm.calc_volume(signed=True) > 0
uv = bm.loops.layers.uv.new('UVMap')
for face in bm.faces:
    horizontal = x if abs(face.normal.dot(x)) < .9 else y
    vertical = y if abs(face.normal.z) > .9 else up
    for loop in face.loops:
        pt = loop.vert.co-a
        loop[uv].uv = (pt.dot(horizontal), pt.dot(vertical))
detail = bpy.data.meshes.new('PUSH_Loading_Canopy')
bm.to_mesh(detail)
bm.free()
for i in (2, 8, 13):
    detail.materials.append(m.materials[i])
assert not detail.validate()
obj = bpy.data.objects.new(detail.name, detail)
shell.users_collection[0].objects.link(obj)
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
