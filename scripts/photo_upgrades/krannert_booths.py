"""Blender --python krannert_booths.py -- SOURCE.blend OUTPUT.blend.

Parrish Library. Four 48-inch tables from the MEL plan, paired curved
banquettes from the Purdue photo. Arc profiles and spacing are estimates.
"""

import hashlib
import sys
from math import cos, sin, pi, radians
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "d8b796997eb11d7c1a221a37a4e283e059ebc66900920734c321b4f02b28ddaa"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
prefix = "KRAN_Int_2F_Parrish_"
centers = [9.7, 12.85, 16.0, 19.15]
photo = bpy.data.objects["Photographic revision 45"]
collection = photo.users_collection[0]


def vertices(mesh, start, end):
    return {v for p in mesh.polygons[start:end] for v in p.vertices}


def remove(obj, start, end):
    mesh = obj.data
    assert len(mesh.polygons) == end and mesh.users == 1
    ids = vertices(mesh, start, end)
    assert ids.isdisjoint(vertices(mesh, 0, start))
    if not start:
        bpy.data.objects.remove(obj, do_unlink=True)
        return
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in ids], context="VERTS")
    bm.to_mesh(mesh)
    bm.free()
    assert len(mesh.polygons) == start


for key, start, end in [
    ("silver", 18, 594),
    ("int_oak", 120, 174),
    ("dark_bronze", 1690, 1720),
    ("dr_blue", 672, 2280),
    ("int_walnut", 0, 408),
]:
    remove(bpy.data.objects[prefix + key], start, end)
# Shift only the three existing laptops with their tables.
for j, x in enumerate(centers[:3]):
    old = 10.5 + 4 * j
    for i in vertices(photo.data, 1766 + 112 * j, 1878 + 112 * j):
        v = photo.data.vertices[i]
        assert abs(v.co.x - old) < 0.24 and v.co.z >= 5.369
        v.co.x, v.co.y = x - (v.co.y + 1.6), -1.6 + (v.co.x - old)
remove(photo, 2102, 5552)

mesh = bpy.data.meshes.new(prefix + "Booth")
for label, color in [
    ("Claret", (0.36, 0.022, 0.036)),
    ("Indigo", (0.023, 0.037, 0.085)),
    ("Espresso", (0.128, 0.062, 0.039)),
    ("Graphite", (0.035, 0.033, 0.032)),
]:
    mat = bpy.data.materials.new(prefix + label)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = 0.82 if len(mesh.materials) < 2 else 0.43
    if label == "Indigo":
        tex = tree.nodes.new("ShaderNodeTexChecker")
        tex.inputs["Scale"].default_value = 145
        tex.inputs["Color1"].default_value = (*color, 1)
        tex.inputs["Color2"].default_value = (0.068, 0.085, 0.15, 1)
        tree.links.new(tex.outputs[0], shader.inputs["Base Color"])
    mesh.materials.append(mat)
bm = bmesh.new()


def sweep(profile, material, angle=None):
    """Sweep a closed radial section around a table or along a seat."""
    n = 96 if angle is None else 144
    rings = []
    for j in range(n + int(angle is not None)):
        a = 2 * pi * j / n if angle is None else angle + radians(104 * (j / n - 0.5))
        rib = 0.005 * cos(2 * pi * j / 6) if material == 0 else 0
        rings.append(
            [
                bm.verts.new(((r + rib) * cos(a), (r + rib) * sin(a), z))
                for r, z in profile
            ]
        )

    def face(vs, smooth=False):
        f = bm.faces.new(vs)
        f.material_index = material
        f.smooth = smooth

    if angle is None:
        for k in (0, -1):
            face([ring[k] for ring in rings])
        rings.append(rings[0])
    else:
        face(rings[0])
        face(rings[-1])
    for left, right in zip(rings, rings[1:]):
        for k in range(int(angle is None), len(profile)):
            face([left[k - 1], left[k], right[k], right[k - 1]], material < 2)


sweep([(0.36, 0), (0.36, 0.018), (0.33, 0.032), (0.069, 0.032), (0.069, 0.715)], 3)
sweep([(0.597, 0.715), (0.6096, 0.724), (0.6096, 0.761), (0.602, 0.77)], 2)
for a in (0, pi):
    sweep([(0.82, 0), (1.16, 0), (1.16, 0.32), (0.82, 0.32)], 3, a)
    sweep(
        [
            (0.79, 0.32),
            (1.16, 0.32),
            (1.16, 0.455),
            (0.80, 0.455),
            (0.765, 0.44),
            (0.754, 0.41),
            (0.754, 0.35),
        ],
        1,
        a,
    )
    sweep(
        [
            (1.02, 0.455),
            (1.16, 0.455),
            (1.16, 1.02),
            (1.14, 1.04),
            (1.09, 1.04),
            (1.065, 1.014),
        ],
        1,
        a,
    )
    sweep(
        [
            (1.165, 0),
            (1.26, 0),
            (1.26, 1.26),
            (1.25, 1.28),
            (1.175, 1.28),
            (1.165, 1.26),
        ],
        0,
        a,
    )
assert all(e.is_manifold for e in bm.edges)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bm.to_mesh(mesh)
bm.free()
assert not mesh.validate()
scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()
for x in centers:
    for i in range(72):
        a = 2 * pi * i / 72
        for r in (0.3, 0.86, 1.22):
            hit, p, _, _, o, _ = scene.ray_cast(
                deps,
                Vector((x + r * cos(a), -1.6 + r * sin(a), 5.30)),
                Vector((0, 0, -1)),
            )
            assert hit and abs(p.z - 4.6) < 0.001, (p, o)
    obj = bpy.data.objects.new(mesh.name, mesh)
    obj.location = (x, -1.6, 4.6)
    collection.objects.link(obj)
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
