"""Blender --python university_hall_coffers.py -- SOURCE.blend OUTPUT.blend.

University Hall, MSKTD views v12 and v14. Panel spacing and profiles are
visual estimates. Restrict both changes to the reviewed baseline geometry.
"""
import hashlib
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert hashlib.sha256(src.read_bytes()).hexdigest() == (
    "ad41554a5e97f65251de8139f0dc0d9df1e8377a462cb47c247774ae778e0577"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
acoustic = bpy.data.objects["Int_AcousticCharcoal"].data
assert acoustic.materials[0].name == "UH_Int_Acoustic_Charcoal"
# The wall display shares this mesh. Only change the two overhead grids.
grid = [p for p in acoustic.polygons if p.center.z > 10.31]
assert len(grid) == 132 and all(p.material_index in (1, 2) for p in grid)
for face in grid:
    face.material_index = 0

oak = bpy.data.objects["Int_Woodwork"]
bm = bmesh.new()


def frame(index, start, length, count):
    face = oak.data.polygons[index]
    normal = face.normal.copy()
    origin = min((oak.data.vertices[i].co for i in face.vertices),
                 key=lambda v: (v.z, v.x))
    up = Vector((0, 0, 1))
    along = normal.cross(up)
    if along.x < 0:
        along.negate()
    assert abs(origin.z - 7) < .001 and abs(normal.y) > .99

    def rail(x, z, width, height, depth):
        verts = bmesh.ops.create_cube(bm, size=1)["verts"]
        center = origin + along * (start + x) + up * z + normal * (depth / 2)
        for vert in verts:
            a, b, c = vert.co
            vert.co = (center + along * (width * a) + up * (height * c)
                       + normal * (depth * b * normal.y / abs(normal.y)))

    # The existing flat oak forms the inset field below the projecting cap.
    rail(length / 2, .042, length, .084, .018)
    rail(length / 2, .81, length, .08, .018)
    pitch = (length - .068) / count
    for i in range(count + 1):
        x = .034 + i * pitch
        rail(x, .427, .068, .686, .018)
        if i < count:
            for edge in (x + .041, x + pitch - .041):
                rail(edge, .427, .014, .686, .009)
            for z in (.091, .763):
                rail(x + pitch / 2, z, pitch - .096, .014, .009)


# Stop at the glass partition and clear the door casings.
frame(634, .04, 6.58, 11)
frame(1076, .10, 3.29, 6)
bmesh.ops.bevel(bm, geom=list(bm.edges), offset=.002, segments=2, affect='EDGES')
bm.normal_update()
assert all(e.is_manifold for e in bm.edges)
mesh = bpy.data.meshes.new("Int_SeminarPanelMouldings")
bm.to_mesh(mesh)
bm.free()
assert not mesh.validate()
mesh.materials.append(oak.data.materials[0])
obj = bpy.data.objects.new(mesh.name, mesh)
oak.users_collection[0].objects.link(obj)
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
