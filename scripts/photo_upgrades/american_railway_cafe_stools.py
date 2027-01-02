"""Rebuild the four work-cafe stools from interior_structurepoint_03_1f_work_cafe_stair.jpg:
orange seat pad, curved grey shell back, thin splayed legs and a foot ring.
Dimensions are photo estimates. Run on a saved library:
    blender -b modular/buildings/american_railway_building.blend --python this_file.py [-- out.blend]
"""
import math
import sys

import bmesh
import bpy
from mathutils import Vector

TOP = 0.856  # each stool's object origin is at seat-top height


def build(mesh_name, materials):
    names = [m.name for m in materials]
    orange, grey, metal = (names.index(f"RAIL3 | {n}") for n in ("orange", "seatgray", "satin aluminum"))
    bm = bmesh.new()

    def hexa(pts, mat):
        v = [bm.verts.new((x, y, z - TOP)) for x, y, z in pts]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            bm.faces.new([v[i] for i in f]).material_index = mat

    def slab(hx, hy, z0, z1, mat):
        ring = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
        hexa([(x, y, z0) for x, y in ring] + [(x, y, z1) for x, y in ring], mat)

    def tube(a, b, r, mat, segs=8):
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        s = d.orthogonal().normalized()
        t = d.cross(s)
        rings = [[bm.verts.new(p + (s * math.cos(2 * math.pi * i / segs)
                                    + t * math.sin(2 * math.pi * i / segs)) * r - Vector((0, 0, TOP)))
                  for i in range(segs)] for p in (a, b)]
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i])).material_index = mat
        bm.faces.new(rings[0][::-1]).material_index = mat
        bm.faces.new(rings[1]).material_index = mat

    slab(0.215, 0.205, 0.800, 0.822, grey)     # shell under the pad
    slab(0.195, 0.185, 0.822, 0.856, orange)   # seat pad

    n, half, depth = 8, 0.200, 0.055           # curved backrest, open above the seat

    def y_at(x):
        return 0.250 - depth * (x / half) ** 2

    for i in range(n):
        x0, x1 = -half + 2 * half * i / n, -half + 2 * half * (i + 1) / n
        lo = [(x0, y_at(x0) - 0.016, 1.000), (x1, y_at(x1) - 0.016, 1.000),
              (x1, y_at(x1), 1.000), (x0, y_at(x0), 1.000)]
        hexa(lo + [(x, y + 0.015, 1.205) for x, y, _ in lo], grey)
    for sx in (-1, 1):
        tube((sx * 0.185, 0.180, 0.805), (sx * 0.185, y_at(0.185) - 0.006, 1.035), 0.017, grey)

    feet = {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            upper, lower = (sx * 0.165, sy * 0.155, 0.802), (sx * 0.215, sy * 0.210, 0.080)
            tube(upper, lower, 0.012, metal)
            k = (upper[2] - 0.380) / (upper[2] - lower[2])
            feet[sx, sy] = tuple(upper[i] + (lower[i] - upper[i]) * k for i in range(3))
    ring = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for a, b in zip(ring, ring[1:] + ring[:1]):
        tube(feet[a], feet[b], 0.009, metal)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(mesh_name)
    bm.to_mesh(me)
    bm.free()
    for m in materials:
        me.materials.append(m)
    return me


for index in range(1, 5):
    obj = bpy.data.objects[f"RAIL_stool_{index:02d}"]
    old = obj.data
    name = old.name
    obj.data = build(name + "_new", list(old.materials))
    if not old.users:
        bpy.data.meshes.remove(old)
    obj.data.name = name
    assert not obj.data.validate(), name

out = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else bpy.data.filepath
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy="--" in sys.argv)
