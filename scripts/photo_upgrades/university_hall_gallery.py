"""Blender --python university_hall_gallery.py -- SOURCE.blend OUTPUT.blend.

MSKTD v12 and v16. Transverse strips separate the dark gallery coffers.
The number of bays, fixture spacing and reveal dimensions are estimates.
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
    == "7ad427adfca1519b045a67c5a9129de1c2e2e2430a1fd7c1968627dd5b9b7bab"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
wall = bpy.data.objects["Int_Walls"]
origin = wall.data.polygons[354].center.copy()
assert abs(origin.z - 10.33) < 0.001
v = [wall.data.vertices[i].co for i in wall.data.polygons[354].vertices]
along = (v[1] - v[0]).normalized()
across = (v[2] - v[1]).normalized()
assert along.y > 0.99 and across.x > 0.99


# Remove only the freestanding boxes which make up the original ceiling.
def remove(name, start, stop):
    obj = bpy.data.objects[name]
    mesh = obj.data
    assert mesh.users == 1
    indices = {i for p in mesh.polygons[start:stop] for i in p.vertices}
    assert len(indices) == (stop - start) // 6 * 8
    assert all(10.30 < mesh.vertices[i].co.z < 10.76 for i in indices)
    count = len(mesh.polygons)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in indices], context="VERTS")
    bm.to_mesh(mesh)
    bm.free()
    assert len(mesh.polygons) == count - (stop - start) and not mesh.validate()


remove("Int_AcousticCharcoal", 6, 138)
remove("Int_Walls", 354, 360)
remove("Int_CeilingLEDs", 156, 186)
mesh = bpy.data.meshes.new("UH_GalleryRecesses")
for m in ("UH_Int_Acoustic_Charcoal", "UH_Int_Plaster_White", "UH_Int_LED_Light"):
    mesh.materials.append(bpy.data.materials[m])
bm = bmesh.new()
points = {}


def vert(x, y, z):
    key = tuple(round(t, 6) for t in (x, y, z))
    if key not in points:
        points[key] = bm.verts.new(origin + across * x + along * y + Vector((0, 0, z)))
    return points[key]


def ring(x, y, w, h, z):
    return [
        vert(x + a * w / 2, y + b * h / 2, z)
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ]


def face(vs, mat):
    bm.faces.new(vs).material_index = mat


def sides(a, b, mat):
    for i in range(4):
        face([a[i - 1], a[i], b[i], b[i - 1]], mat)


# Shared corners give each intersection a continuous underside.
ys = [
    -4.25,
    -3.42,
    -2.59,
    -1.76,
    -1.25,
    -0.416667,
    0.416667,
    1.25,
    1.76,
    2.59,
    3.42,
    4.25,
]
for j, (lo, hi) in enumerate(zip(ys, ys[1:])):
    for i in range(6):
        x = (i - 2.5) * 1.52
        y = (lo + hi) / 2
        h = hi - lo
        strip = j in (3, 7)
        base = ring(x, y, 1.52, h, 0)
        top = ring(x, y, 1.52, h, 0.36)
        face(top, 0)
        for k, edge in enumerate((i == 0, j == 0, i == 5, j == len(ys) - 2)):
            if edge:
                face([base[k - 1], base[k], top[k], top[k - 1]], 1)
        if strip:
            trim = ring(x, y, 0.198, 0.198, 0)
            well = ring(x, y, 0.16, 0.16, 0.026)
            sides(base, trim, 1)
            sides(trim, well, 1)
            face(well, 2)
        else:
            lip = ring(x, y, 1.446, h - 0.074, 0)
            back = ring(x, y, 1.446, h - 0.074, 0.30)
            sides(base, lip, 0)
            sides(lip, back, 0)
            face(back, 0)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
assert all(f.calc_area() > 1e-7 for f in bm.faces)
bm.to_mesh(mesh)
bm.free()
assert not mesh.validate()
obj = bpy.data.objects.new(mesh.name, mesh)
wall.users_collection[0].objects.link(obj)
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
