"""Blender --python university_lutheran_seating.py -- SOURCE.blend OUTPUT.blend.

Compare cc_lutheran_1 and cc_lutheran_3. The widths and colors are estimates.
"""

import hashlib
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "1d20bba4e6b9932a30b6e62ca26cb4296e27e3c23fa8c72b9bcf3a758191f19b"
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


mesh = bpy.data.objects["ULu_Interior_Floor3_Sanctuary"].data
assert mesh.materials[7].name == "ULu_Dark_Walnut"
shell = bpy.data.materials.new("ULu_CharcoalChairShell")
shell.use_nodes = True
shell.diffuse_color = (0.022, 0.017, 0.015, 1)
shader = shell.node_tree.nodes["Principled BSDF"]
shader.inputs["Base Color"].default_value = shell.diffuse_color
shader.inputs["Roughness"].default_value = 0.4
mesh.materials.append(shell)
bm = bmesh.new()
bm.from_mesh(mesh)
backs = legs = rails = 0
for faces, vs, span in islands(bm, 7):
    if len(vs) != 8:
        continue
    if span in {(8.015, 8.185), (8.165, 8.315)}:
        backs += 1
    elif span in {(7.83, 7.86), (7.619, 7.641), (7.778, 7.792)}:
        rails += 1
    elif span in {
        (7.454, 7.871),
        (7.454, 7.866),
        (7.453, 7.872),
        (7.453, 7.867),
        (7.867, 8.133),
        (7.866, 8.134),
    }:
        legs += 1
        # Narrow each end around its own center so the leg keeps its rake.
        for upper in (False, True):
            end = (
                sorted(vs, key=lambda v: v.co.z)[4:]
                if upper
                else sorted(vs, key=lambda v: v.co.z)[:4]
            )
            center = sum((v.co for v in end), Vector()) / 4
            for v in end:
                v.co.xy = center.xy + (v.co.xy - center.xy) * 0.76
    else:
        continue
    for face in faces:
        face.material_index = len(mesh.materials) - 1
assert (backs, legs, rails) == (450, 450, 375)
finish(mesh, bm)

mesh = bpy.data.objects["ULu_Interior_Floor1_FuelCafe"].data
assert mesh.materials[11].name == "ULu_Mustard_Fabric"
bm = bmesh.new()
bm.from_mesh(mesh)
count = 0
for faces, vs, span in islands(bm, 12):
    # One lounge group. Leave the adjacent cream sofa and cafe stools alone.
    if (
        span in {(0.336, 0.461), (0.452, 0.474), (0.133, 0.323)}
        and max(v.co.y for v in vs) < 0
    ):
        for f in faces:
            f.material_index = 11
        count += 1
assert count == 11
finish(mesh, bm)
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
