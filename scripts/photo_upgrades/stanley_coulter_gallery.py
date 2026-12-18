"""Blender --python stanley_coulter_gallery.py -- SOURCE.blend OUTPUT.blend.

Purdue English front view. The tint and bar profiles are visual estimates.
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
    == "ad6c53efe074f17c8c40eb7eccafc5ac04f767a717a2c22cf49788e78a269d30"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
windows = bpy.data.objects["SC_Exterior_Windows_And_Doors"]
mesh = windows.data
glass = mesh.materials[2].copy()
glass.name = "SC_SouthGalleryGlass"
# Preserve the existing angle-dependent reflections. Light crosses two faces.
glass.node_tree.nodes["Transparent BSDF"].inputs["Color"].default_value = (
    0.43,
    0.545,
    0.64,
    1,
)
mesh.materials.append(glass)
bm = bmesh.new()
for index in (218, 472, 726, 980, 1234):
    pane = mesh.polygons[index]
    assert pane.area > 12 and abs(pane.center.z - 8.13) < 0.01
    for face in mesh.polygons[index : index + 6]:
        assert face.material_index == 2
        face.material_index = len(mesh.materials) - 1
    edge = sorted(
        [mesh.vertices[i].co for i in pane.vertices], key=lambda a: (a.z, a.x)
    )
    along = (edge[1] - edge[0]).normalized()
    up = Vector((0, 0, 1))
    inward = up.cross(along)
    width = (edge[1] - edge[0]).length
    assert 4 < width < 4.2 and inward.y > 0.99
    # Three tall lower lights in each bay, each with one fine vertical bar.
    for j in (-1, 0, 1):
        center = pane.center + along * (j * (width + 0.124) / 3) - inward * 0.014
        center.z = (6.642 + 8.814) / 2
        for vert in bmesh.ops.create_cube(bm, size=1)["verts"]:
            x, y, z = vert.co
            vert.co = (
                center
                + along * (x * 0.025)
                + inward * (y * 0.028)
                + up * (z * (8.814 - 6.642))
            )
bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.0015, segments=2, affect="EDGES")
bm.normal_update()
bars = bpy.data.meshes.new("SC_GalleryGlazingBars")
bm.to_mesh(bars)
bm.free()
assert not bars.validate()
bars.materials.append(mesh.materials[0])
windows.users_collection[0].objects.link(bpy.data.objects.new(bars.name, bars))
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
