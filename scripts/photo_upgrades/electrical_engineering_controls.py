"""Blender --python electrical_engineering_controls.py -- SOURCE.blend OUTPUT.blend."""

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
    == "53aff622457e8bae13501057cdc462d739b84d58317aafff92ee15d9cac2f51e"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
# MSKTD 2025 photo 06. Controls and vent spacing are approximations.
prefix = "BHEE_Int_1F_LabFurn_"
case = bpy.data.objects[prefix + "int_equip"]
tops = [
    p
    for p in case.data.polygons
    if p.normal.z > 0.99 and p.center.z > 5.17 and p.center.y > 5
]
assert len(tops) == 6


def near(pt):
    return any((p.center - pt).length < 0.43 for p in tops)


metal = bpy.data.objects[prefix + "silver"].data
bm = bmesh.new()
bm.from_mesh(metal)
old = [v for v in bm.verts if near(v.co)]
assert len(old) == 216
bmesh.ops.delete(bm, geom=old, context="VERTS")
bm.to_mesh(metal)
bm.clear()
wave = bpy.data.objects[prefix + "int_scope_wave"].data
glass = bpy.data.materials.new("BHEE smoked instrument glass")
glass.diffuse_color = (0.018, 0.042, 0.052, 1)
glass.roughness = 0.21
shader = glass.node_tree.nodes.get("Principled BSDF")
shader.inputs["Base Color"].default_value = glass.diffuse_color
shader.inputs["Roughness"].default_value = .31
wave.materials.append(glass)
for p in wave.polygons:
    if near(p.center):
        p.material_index = 1


def part(x, y, z, w, d, h, slot=0, dial=False):
    m = frame @ Matrix.Translation((x, y, z))
    if dial:
        vs = bmesh.ops.create_cone(
            bm,
            segments=20,
            cap_ends=True,
            radius1=w,
            radius2=w,
            depth=d,
            matrix=m @ Matrix.Rotation(1.57079633, 4, "X"),
        )["verts"]
    else:
        vs = bmesh.ops.create_cube(
            bm, size=1, matrix=m @ Matrix.Diagonal((w, d, h, 1))
        )["verts"]
    for v in vs:
        for face in v.link_faces:
            face.material_index = slot


for p in tops:
    a, b, c, _ = [case.data.vertices[i].co for i in p.vertices]
    frame = (
        Matrix(((b - a).normalized(), (c - b).normalized(), Vector((0, 0, 1))))
        .transposed()
        .to_4x4()
    )
    frame.translation = p.center
    part(0.155, -0.174, -0.125, 0.156, 0.009, 0.228, 1)
    for i in range(3):
        z = -0.058 - i * 0.062
        part(0.185, -0.182, z, 0.025, 0.009, 0, 0, True)
        part(0.185, -0.195, z, 0.019, 0.019, 0, 1, True)
        part(0.185, -0.205, z + 0.01, 0.003, 0.002, 0.013)
        for j in range(2):
            part(0.103 + j * 0.032, -0.183, z, 0.022, 0.011, 0.014, 2 if i == j else 0)
    for j in range(12):
        part(0.2408, -0.086 + j * 0.019, -0.125, 0.002, 0.009, 0.115)
    part(-0.168, -0.174, -0.229, 0.056, 0.009, 0.012, 2)

assert all(e.is_manifold for e in bm.edges)
mesh = bpy.data.meshes.new("BHEE instrument panels")
bm.to_mesh(mesh)
bm.free()
for material in (
    bpy.data.objects[prefix + "dark_metal"].data.materials[0],
    metal.materials[0],
    wave.materials[0],
):
    mesh.materials.append(material)
assert not mesh.validate()
obj = bpy.data.objects.new(mesh.name, mesh)
case.users_collection[0].objects.link(obj)
bevel = obj.modifiers.new("Panel edges", "BEVEL")
bevel.width = 0.0006
bevel.segments = 2
bevel.limit_method = "ANGLE"
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
