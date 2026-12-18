"""Light the Rice studio wall from its recessed fixtures, guided by Purdue ECE.

The beam angles and output approximate rice.jpg. Retain the regular perimeter
row and remove the four extra coplanar discs clustered above the lettering.
"""

import hashlib
import sys
from math import radians
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "a51e1693b37293c881e8642f94d4f4412832a718cb1f0b953923cb5f6dc694c7"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
ceiling = bpy.data.objects["MSEE2_ceilings"]
mesh = ceiling.data
bm = bmesh.new()
bm.from_mesh(mesh)
bm.faces.ensure_lookup_table()
row = [bm.faces[i] for i in range(593, 605, 2)]
extras = [bm.faces[i] for i in range(619, 623)]
assert all(
    mesh.materials[f.material_index].name == "MSEE2_pendant_rice" and f.normal.z < -0.99
    for f in row + extras
)
centers = [ceiling.matrix_world @ f.calc_center_median() for f in row]
remove = [v for f in extras for v in f.verts]
assert len(remove) == 48 and all(len(v.link_faces) == 1 for v in remove)
bmesh.ops.delete(bm, geom=remove, context="VERTS")
bm.to_mesh(mesh)
bm.free()
assert not mesh.validate()

up = Vector((0, 0, 1))
toward_wall = up.cross((centers[-1] - centers[0]).normalized())
for i, center in enumerate(centers):
    lamp = bpy.data.lights.new(f"MSEE Rice wall wash {i + 1}", "SPOT")
    lamp.energy = 20
    lamp.color = (1, 0.91, 0.8)
    lamp.shadow_soft_size = 0.055
    lamp.spot_size = radians(150)
    lamp.spot_blend = 0.72
    obj = bpy.data.objects.new(lamp.name, lamp)
    ceiling.users_collection[0].objects.link(obj)
    obj.parent = ceiling.parent
    obj.location = center - up * 0.018
    obj.rotation_euler = (
        (toward_wall * 0.61 - up * 0.77).to_track_quat("-Z", "Y").to_euler()
    )
# Isolate the satin face finish from the shared lettering material.
letters = bpy.data.objects["MSEE2_rice_lettering"].data
finish = letters.materials[0].copy()
finish.name = "MSEE_Rice_Satin"
shader = finish.node_tree.nodes["Principled BSDF"]
shader.inputs["Metallic"].default_value = 0.22
shader.inputs["Roughness"].default_value = 0.47
letters.materials[0] = finish
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
