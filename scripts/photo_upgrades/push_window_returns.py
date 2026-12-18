"""Blender --python push_window_returns.py -- SOURCE.blend OUTPUT.blend.

Fit continuous pale returns and dark glazing gaskets to the northwest end.
Window locations from the shell. Profiles estimated from the northwest views.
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
    == "fcd58399a8cb3c33a4e944d102139aa7886450c4dbdf253db9eb2f9b18dbaa1a"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
shell = bpy.data.objects["PUSH_Exterior_Shell"]
mesh = shell.data
bm = bmesh.new()
up = Vector((0, 0, 1))


def surround(center, normal, profile, slot):
    axis = up.cross(normal)
    rings = []
    for depth, w, h in profile:
        rings.append(
            [
                bm.verts.new(center + normal * depth + axis * (x * w) + up * (z * h))
                for x, z in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            ]
        )
    for a, b in zip(rings, rings[1:] + rings[:1]):
        for j in range(4):
            face = bm.faces.new([a[j - 1], a[j], b[j], b[j - 1]])
            face.material_index = slot


for first in (17669, 17759, 17849, 17999, 18089, 18179):
    low, high = mesh.polygons[first], mesh.polygons[first + 6]
    assert low.material_index == high.material_index == 5
    n = low.normal.copy()
    center = (low.center + high.center) / 2
    assert abs(high.center.z - low.center.z - 0.834) < 0.001
    # Mitered rebate from the outer stone to the face of the aluminum sash.
    surround(
        center,
        n,
        [
            (0.037, 0.696, 0.846),
            (0.176, 0.696, 0.846),
            (0.206, 0.707, 0.857),
            (0.231, 0.707, 0.857),
            (0.231, 0.725, 0.875),
            (0.181, 0.725, 0.875),
            (0.174, 0.710, 0.860),
            (0.037, 0.710, 0.860),
        ],
        0,
    )
    # Continuous jamb seals also cover the joints where the three horizontal
    # frame members stop just short of each upright.
    for side in (-1, 1):
        for v in bmesh.ops.create_cube(bm, size=1)["verts"]:
            x, y, z = v.co
            v.co = (
                center
                + up.cross(n) * (side * 0.665 + x * 0.012)
                + n * (0.027 + y * 0.008)
                + up * z * 1.696
            )
            for f in v.link_faces:
                f.material_index = 1
    for pane in (low, high):
        surround(
            pane.center,
            n,
            [
                (0.0, 0.653, 0.386),
                (0.012, 0.653, 0.386),
                (0.023, 0.661, 0.394),
                (0.023, 0.671, 0.403),
                (0.0, 0.671, 0.403),
            ],
            1,
        )
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.0009, segments=2, affect="EDGES")
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
data = bpy.data.meshes.new("PUSH_Northwest_Reveals")
bm.to_mesh(data)
bm.free()
assert not data.validate()
for i in (2, 8):
    data.materials.append(mesh.materials[i])
obj = bpy.data.objects.new(data.name, data)
shell.users_collection[0].objects.link(obj)
obj.parent = shell.parent
obj.matrix_world = shell.matrix_world.copy()
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
