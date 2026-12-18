"""Blender --python push_loading_dock.py -- SOURCE.blend OUTPUT.blend.

PUSH southwest service area, gsv_sw_ramp_closeup.jpg. End profiles and paint
widths are estimates. Use the dock edge as the local horizontal reference.
"""

from pathlib import Path
import sys
import hashlib
import bmesh
import bpy
from mathutils import Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "9cfc91b9d29a3ac83fdad86b6528e5b0f36365b754819faadcd287897a188542"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
shell = bpy.data.objects["PUSH_Exterior_Shell"]
mesh = shell.data
a, b, c, d = [mesh.vertices[i].co.copy() for i in mesh.polygons[21542].vertices]
u = (d - a).normalized()
v = (a - b).normalized()
up = Vector((0, 0, 1))
origin = a - up * a.z
assert 4.66 < (d - a).length < 4.68
bm = bmesh.new()


def block(x, y, bottom, width, depth, height, material, taper=0):
    verts = bmesh.ops.create_cube(bm, size=1)["verts"]
    for vert in verts:
        i, j, k = vert.co
        h = k + 0.5
        vert.co = (
            origin
            + u * (x + i * (width - h * taper))
            + v * (y + j * (depth - h * taper))
            + up * (bottom + h * height)
        )
        for f in vert.link_faces:
            f.material_index = material


# Retain the three existing bumpers. Fit yellow patches in the gaps and
# a thin light cap over the slab, matching the bands above the recessed face.
for x in (0.69, 2.29, 3.885):
    block(x, 0.084, 0.646, 0.69, 0.04, 0.341, 1)
for x in (1.49, 3.09):
    block(x, 0.014, 0.682, 0.49, 0.106, 0.295, 0)
block(2.335, -0.63, 1.02, 4.69, 1.46, 0.042, 2)
# Place guards inside the two masonry returns, outside the working face.
for x, y in ((-0.065, 0.58), (4.93, 4.42)):
    block(x, y, 0.012, 0.30, 0.44, 0.115, 0)
    block(x, y, 0.127, 0.28, 0.40, 0.46, 0, 0.12)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.009, segments=2, affect="EDGES")
bm.normal_update()
assert all(e.is_manifold for e in bm.edges)
detail = bpy.data.meshes.new("PUSH_DockBumpersAndGuards")
bm.to_mesh(detail)
bm.free()
assert not detail.validate()
for i in (9, 17, 2):
    detail.materials.append(mesh.materials[i])
shell.users_collection[0].objects.link(bpy.data.objects.new(detail.name, detail))
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
