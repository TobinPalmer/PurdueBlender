"""Blender --python university_lutheran_cafe.py -- SOURCE.blend OUTPUT.blend.

Compare cc_lutheran_3 and cc_lutheran_4. The widths and colors are estimates.
"""

import hashlib
import sys
from itertools import pairwise
from math import cos, pi, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "bf58d3f3e410d4258ca4aaf9eeec1b587503d4b13812b3a036befa24394b820c"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)


def islands(bm, index):
    for f in bm.faces:
        if f.tag or f.material_index != index:
            continue
        queue = [f]
        faces = []
        vertices = set()
        while queue:
            face = queue.pop()
            if face.tag:
                continue
            face.tag = True
            faces.append(face)
            vertices.update(face.verts)
            for edge in face.edges:
                queue.extend(edge.link_faces)
        zs = [v.co.z for v in vertices]
        yield faces, vertices, (round(min(zs), 3), round(max(zs), 3))


def finish(mesh, bm):
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    assert not mesh.validate()


mesh = bpy.data.objects["ULu_Interior_Floor1_FuelCafe"].data


def local_material(index, name):
    mat = mesh.materials[index].copy()
    mat.name = name
    mesh.materials.append(mat)
    return mat


# D shows large irregular loops against a dark woven ground.
fabric = local_material(13, "ULu_Cafe_Loop_Weave")
tree = fabric.node_tree
cells = tree.nodes["Voronoi Texture"]
cells.voronoi_dimensions = "2D"
cells.distance = "EUCLIDEAN"
cells.feature = "SMOOTH_F1"
cells.inputs["Smoothness"].default_value = 0.46
cells.inputs["Randomness"].default_value = 0.86
cells.inputs["Scale"].default_value = 5.6
ramp = tree.nodes["Color Ramp"].color_ramp
ramp.interpolation = "EASE"
ramp.elements.remove(ramp.elements[-1])
for i, (pos, rgb) in enumerate(
    [
        (0, (0.045, 0.032, 0.025)),
        (0.23, (0.064, 0.046, 0.03)),
        (0.32, (0.126, 0.094, 0.068)),
        (0.43, (0.087, 0.08, 0.075)),
        (0.53, (0.033, 0.029, 0.029)),
        (0.75, (0.096, 0.077, 0.058)),
    ]
):
    e = ramp.elements.new(pos) if i else ramp.elements[0]
    e.position = pos
    e.color = (*rgb, 1)

bm = bmesh.new()
bm.from_mesh(mesh)
backs = []
upper = []
remove = []
for faces, vs, span in islands(bm, 13):
    if span not in {(0.468, 0.708), (0.658, 0.838)}:
        continue
    remove.extend(vs)
    if span[0] > 0.5:
        upper.append(sum((v.co for v in vs), Vector()) / 8)
        continue
    center = sum((v.co for v in vs), Vector()) / 8
    edge = max((e for face in faces for e in face.edges), key=lambda e: e.calc_length())
    axis = (edge.verts[1].co - edge.verts[0].co).normalized()
    backs.append((center, axis, edge.calc_length()))
assert len(backs) == 7 and len(remove) == 112
bmesh.ops.delete(bm, geom=remove, context="VERTS")
uv = bm.loops.layers.uv.active
up = Vector((0, 0, 1))
for center, axis, width in backs:
    # Lean back toward the upper cushion while keeping contact at seat height.
    depth = up.cross(axis)
    closest = min(
        upper,
        key=lambda p: (p - center).length,
    )
    if (closest - center).dot(depth) < 0:
        depth = -depth
    if up.cross(axis).dot(depth) < 0:
        axis = -axis
    # Rounded rectangular sections follow the seat rake. The end rings
    # draw inward so the piping edge rolls into the front and rear faces.
    rings = []
    for y, inset in [
        (-0.063, 0.024),
        (-0.061, 0.014),
        (-0.056, 0.007),
        (-0.049, 0.002),
        (-0.039, 0),
        (0.039, 0),
        (0.049, 0.002),
        (0.056, 0.007),
        (0.061, 0.014),
        (0.063, 0.024),
    ]:
        ring = []
        for j, (sx, sz) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
            for k in range(7):
                theta = (j + k / 6) * pi / 2
                x = sx * (width / 2 - 0.048) + (0.048 - inset) * cos(theta)
                z = sz * (0.185 - 0.048) + (0.048 - inset) * sin(theta)
                ring.append(
                    bm.verts.new(
                        center
                        + up * (0.064 + z)
                        + axis * x
                        + depth * (y + 0.044 * (z / 0.37 + 0.5))
                    )
                )
        rings.append(ring)
    faces = [bm.faces.new(rings[0]), bm.faces.new(rings[-1][::-1])]
    for front, rear in pairwise(rings):
        for k in range(len(front)):
            face = bm.faces.new((front[k], front[k - 1], rear[k - 1], rear[k]))
            face.smooth = True
            faces.append(face)
    bm.normal_update()
    assert all(e.is_contiguous for f in faces for e in f.edges)
    for f in faces:
        f.material_index = len(mesh.materials) - 1
        for l in f.loops:
            p = l.vert.co
            l[uv].uv = (
                p.dot(axis) + p.dot(depth) * 0.21,
                p.z * 0.73 + p.dot(depth) * 0.48,
            )
finish(mesh, bm)
# E shows an embossed square repeat with panel joints in both directions.
tin = local_material(2, "ULu_Cafe_Pressed_Tin")
tree = tin.node_tree
brick = tree.nodes["Brick Texture"]
brick.inputs["Scale"].default_value = 3.5
brick.inputs["Mortar Size"].default_value = 0.01
brick.offset = 0
brick.inputs["Brick Width"].default_value = 0.5
brick.inputs["Row Height"].default_value = 0.5
cells = tree.nodes["Voronoi Texture"]
cells.voronoi_dimensions = "2D"
cells.distance = "EUCLIDEAN"
cells.inputs["Scale"].default_value = 7
cells.inputs["Randomness"].default_value = 0
relief = tree.nodes.new("ShaderNodeValToRGB")
relief.location = (-140, -410)
r = relief.color_ramp
r.elements[0].color = (0.4, 0.4, 0.4, 1)
for pos, h in [
    (0.12, 0.9),
    (0.18, 0.3),
    (0.36, 0.62),
    (0.44, 0.16),
    (0.49, 0.7),
    (0.6, 0.25),
]:
    r.elements.new(pos).color = (h, h, h, 1)
tree.links.new(cells.outputs["Distance"], relief.inputs[0])
tree.links.new(relief.outputs[0], tree.nodes["Bump"].inputs["Height"])
tree.nodes["Bump"].inputs["Strength"].default_value = 0.21
for p in mesh.polygons:
    if p.material_index == 2:
        p.material_index = len(mesh.materials) - 1
warm = local_material(20, "ULu_Cafe_Pendant_Light")
shader = warm.node_tree.nodes["Principled BSDF"]
shader.inputs["Emission Color"].default_value = (1, 0.77, 0.48, 1)
shader.inputs["Emission Strength"].default_value = 12
for p in mesh.polygons:
    if p.material_index == 20 and p.center.z > 2.3:
        p.material_index = len(mesh.materials) - 1
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
