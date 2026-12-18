"""Fit raised Marriott Hall letters to the existing east brick strip.

Pass the source and output libraries followed by NimbusSans-Bold.otf.
The typeface and satin finish approximate the Purdue Stories photograph.
"""

import hashlib
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

src, dst, font_path = map(Path, sys.argv[-3:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "781aa2f10e659e986905f556987793eede63302b606bae5da5d03200b75d7d84"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
wall = bpy.data.objects["Marriot Hall"]
mesh = wall.data
old = mesh.materials[10]
assert old.name == "MRRT_Sign_Aluminum"
normal = mesh.polygons[575].normal.copy()
up = Vector((0, 0, 1))
right = up.cross(normal).normalized()
anchor = Vector((-261, -324.8086, 4.11))
anchor += normal * (mesh.polygons[575].center - anchor).dot(normal)
bm = bmesh.new()
bm.from_mesh(mesh)
remove = {v for f in bm.faces if f.material_index == 10 for v in f.verts}
assert len(remove) == 328 and all(
    f.material_index == 10 for v in remove for f in v.link_faces
)
bmesh.ops.delete(bm, geom=list(remove), context="VERTS")
bm.to_mesh(mesh)
bm.free()
assert not mesh.validate()

curve = bpy.data.curves.new("Marriott lettering source", "FONT")
font = bpy.data.fonts.load(str(font_path))
curve.font = font
curve.body = "MARRIOTT HALL"
curve.space_character = 1.035
curve.resolution_u = 8
curve.extrude = 0.05
curve.bevel_depth = 0.002
curve.bevel_resolution = 2
text = bpy.data.objects.new("MRRT_East_Lettering", curve)
wall.users_collection[0].objects.link(text)
bpy.context.view_layer.update()
deps = bpy.context.evaluated_depsgraph_get()
letters = bpy.data.meshes.new_from_object(text.evaluated_get(deps))
bpy.data.objects.remove(text, do_unlink=True)
bpy.data.curves.remove(curve)
bpy.data.fonts.remove(font)
bm = bmesh.new()
bm.from_mesh(letters)
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.00001)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
# Preserve the existing wordmark footprint. A slight bevel catches daylight
# along the edges without adding a light source or emissive material.
bounds = [(min(a), max(a)) for a in zip(*(v.co for v in bm.verts))]
for v in bm.verts:
    v.co = Vector(
        ((x - low) / (high - low) - 0.5) * span
        for x, (low, high), span in zip(v.co, bounds, (3.64, 0.34, 0.05))
    )
bm.normal_update()
print("faces and minimum area", len(bm.faces), min(f.calc_area() for f in bm.faces))
assert min(f.calc_area() for f in bm.faces) > 1e-10
bm.to_mesh(letters)
bm.free()
assert not letters.validate()
finish = old.copy()
finish.name = "MRRT_Satin_Lettering"
shader = finish.node_tree.nodes["Principled BSDF"]
shader.inputs["Metallic"].default_value = 0.32
shader.inputs["Roughness"].default_value = 0.43
letters.materials.append(finish)
sign = bpy.data.objects.new("MRRT_East_Lettering", letters)
wall.users_collection[0].objects.link(sign)
sign.matrix_world = Matrix((right, up, normal)).transposed().to_4x4()
sign.location = anchor + normal * 0.025
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
