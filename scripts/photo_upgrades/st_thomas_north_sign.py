"""Blender --python st_thomas_north_sign.py -- SOURCE.blend OUTPUT.blend.

Facade emblem and letter proportions estimated from Home of Purdue 2020 and WBAA 2017.
"""

import hashlib
import sys
from pathlib import Path
import bmesh
import bpy
from mathutils import Matrix, Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "751e8578e16f4661084cd1eb8c8cf9e262583b24a38fece443b4d09749f64d9a"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
main = bpy.data.objects["ST_North_Sign_Main"]
sub = bpy.data.objects["ST_North_Sign_Sub"]
# The lower line spans approximately nine tenths of the main line.
sub.scale.x *= 1.10
finish = bpy.data.materials.new("ST_NorthSignChampagne")
finish.use_nodes = True
finish.diffuse_color = (0.86, 0.71, 0.42, 1)
shader = finish.node_tree.nodes["Principled BSDF"]
shader.inputs["Base Color"].default_value = finish.diffuse_color
shader.inputs["Metallic"].default_value = 0.32
shader.inputs["Roughness"].default_value = 0.36
for sign in (main, sub):
    assert sign.data.users == 1
    sign.data.materials[0] = finish
    sign.data.bevel_depth = 0.002
bm = bmesh.new()
for dx in (-0.206, 0, 0.206):
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=32,
        radius1=0.086,
        radius2=0.086,
        depth=0.045,
        matrix=Matrix.Translation((10.46 + dx, 29.241, 5.734))
        @ Matrix.Rotation(1.570796327, 4, "X"),
    )
    for v in bmesh.ops.create_cube(bm, size=1)["verts"]:
        a, b, c = v.co
        v.co = Vector((10.46 + dx + a * 0.177, 29.241 + b * 0.045, 5.218 + c * 0.375))
for v in bmesh.ops.create_cube(bm, size=1)["verts"]:
    a, b, c = v.co
    v.co = Vector((10.46 + a * 0.594, 29.241 + b * 0.045, 5.517 + c * 0.167))
bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.004, segments=2, affect="EDGES")
bm.normal_update()
assert all(e.is_manifold for e in bm.edges)
mesh = bpy.data.meshes.new("ST_NorthSignEmblem")
bm.to_mesh(mesh)
bm.free()
assert not mesh.validate()
mesh.materials.append(finish)
obj = bpy.data.objects.new(mesh.name, mesh)
main.users_collection[0].objects.link(obj)
obj.parent = main.parent
if obj.parent:
    obj.matrix_parent_inverse = obj.parent.matrix_world.inverted()
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
