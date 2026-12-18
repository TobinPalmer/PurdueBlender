"""Add documented control and connection details to the nearest Knoy lab press."""

import hashlib
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

src, dst = map(Path, sys.argv[-2:])
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "53de42aeb24d08b69733722d0161b26b37d9ecfa1abe1f44157537b06974e3c8"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
base = bpy.data.objects["KNOY2_LabBench_L1_02"]
coll = base.users_collection[0]
dark = bpy.data.materials["KNOY2_Stool_Black"]
silver = bpy.data.materials["KNOY2_Aluminium_Silver"]
bm = bmesh.new()


def box(c, size, mi):
    vs = bmesh.ops.create_cube(bm, size=1)["verts"]
    for v in vs:
        v.co = Vector(c) + Vector(
            (v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])
        )
    for v in vs:
        for f in v.link_faces:
            f.material_index = mi


def cyl(a, b, r, mi):
    axis = Vector(b) - Vector(a)
    vs = bmesh.ops.create_cone(
        bm, cap_ends=True, segments=16, radius1=r, radius2=r, depth=axis.length
    )["verts"]
    q = Vector((0, 0, 1)).rotation_difference(axis.normalized())
    for v in vs:
        v.co = q @ v.co + (Vector(a) + Vector(b)) / 2
    for v in vs:
        for f in v.link_faces:
            f.material_index = mi


# A compact front-edge control box, visible in the L1 lab camera. Four knobs and two
# silver connection loops echo the fixture, controls and connections in source H.
box((-7.2, -35.08, 0.98), (0.72, 0.08, 0.12), 0)
for x in (-7.58, -7.32, -7.06, -6.80):
    cyl((x, -35.18, 1.10), (x, -35.18, 1.20), 0.045, 0)
    cyl((x, -35.18, 1.20), (x, -35.08, 1.25), 0.014, 1)
for x in (-7.48, -6.92):
    cyl((x, -35.0, 1.03), (x, -34.72, 1.03), 0.018, 1)
    cyl((x, -34.72, 1.03), (x, -34.72, 1.24), 0.018, 1)
bm.normal_update()
mesh = bpy.data.meshes.new("KNOY2_Press_Connection_Details")
bm.to_mesh(mesh)
bm.free()
obj = bpy.data.objects.new("KNOY2_Press_Connection_Details", mesh)
coll.objects.link(obj)
obj.data.materials.append(dark)
obj.data.materials.append(silver)
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
