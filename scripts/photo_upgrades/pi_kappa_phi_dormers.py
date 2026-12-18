"""Fit stepped dark casings to the three west dormer windows in chapter photo C."""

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
    == "d6b9bc95480e3440661cd312bf4709561c7727fa608e35bd79739bc20202ee85"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
glass = bpy.data.objects["PKP_ExtTrim_Glass"]
bm = bmesh.new()
up = Vector((0, 0, 1))
for index in (284, 290, 296):
    pane = glass.data.polygons[index]
    assert pane.normal.x < -0.99 and pane.center.z > 4
    across = up.cross(pane.normal).normalized()
    half = [
        max((glass.data.vertices[i].co - pane.center).dot(axis) for i in pane.vertices)
        for axis in (across, up)
    ]
    loops = []
    # Bridge the exposed gap between the old 42 mm frame and 92 mm stone.
    # Return over the glass edge and lap the stone without hiding the center bar.
    for depth, border in (
        (0.001, -0.018),
        (0.065, -0.018),
        (0.065, 0.023),
        (0.095, 0.023),
        (0.095, 0.072),
        (0.112, 0.072),
        (0.112, 0.10),
        (0.092, 0.10),
        (0.092, 0.078),
        (0.042, 0.078),
        (0.042, 0.002),
        (0.001, 0.002),
    ):
        loops.append(
            [
                bm.verts.new(
                    pane.center
                    + depth * pane.normal
                    + x * (half[0] + border) * across
                    + z * (half[1] + border) * up
                )
                for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ]
        )
    for a, b in zip(loops, loops[1:] + loops[:1]):
        for i in range(4):
            bm.faces.new((a[i - 1], a[i], b[i], b[i - 1]))
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.002, segments=2, affect="EDGES")
bm.normal_update()
assert all(e.is_manifold for e in bm.edges)
mesh = bpy.data.meshes.new("PKP_WestDormerCasings")
bm.to_mesh(mesh)
bm.free()
assert not mesh.validate()
mat = bpy.data.materials["PKP West dark bronze"]
mesh.materials.append(mat)
obj = bpy.data.objects.new(mesh.name, mesh)
glass.users_collection[0].objects.link(obj)
obj.parent = glass.parent
obj.matrix_world = glass.matrix_world.copy()
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
