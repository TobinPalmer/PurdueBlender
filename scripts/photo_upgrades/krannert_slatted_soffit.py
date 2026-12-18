"""Warm slatted soffit in Krannert Parrish study area."""

import bpy, sys, hashlib, bmesh
from pathlib import Path
from mathutils import Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "57539a671a1423b3d47e4e3d880e823987223b52be2785c83ed50ca43b838f54"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
obj = bpy.data.objects["KRAN_Int_2F_Ceil_int_ceil_dark"]
wood = bpy.data.objects["KRAN_Int_2F_Parrish_int_light_oak"].data.materials[0]
bm = bmesh.new()


def plank(x, y, z, length, width, depth, slot):
    verts = bmesh.ops.create_cube(bm, size=1)["verts"]
    for vertex in verts:
        a, b, c = vertex.co
        vertex.co = Vector((x + length * a, y + width * b, z + depth * c))
        for face in vertex.link_faces:
            face.material_index = slot


# Reference B shows parallel slats running along the booth row.
# Two modules sit below the existing ceiling. Keep the light and vent
# strip (y >= -0.58) unobstructed. Slat pitch and drop are estimates.
for x in (12.12, 17.72):
    plank(x, -2.04, 8.653, 5.34, 2.72, 0.092, 1)
    for j in range(16):
        plank(x, -3.315 + 0.17 * j, 8.566, 5.34, 0.152, 0.082, 0)
bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.004, segments=2, affect="EDGES")
bm.normal_update()
assert all(e.is_manifold for e in bm.edges)
mesh = bpy.data.meshes.new("KRAN_ParrishWarmSlats")
bm.to_mesh(mesh)
bm.free()
assert not mesh.validate()
mesh.materials.append(wood)
mesh.materials.append(obj.data.materials[0])
obj.users_collection[0].objects.link(bpy.data.objects.new(mesh.name, mesh))
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
