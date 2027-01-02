"""Replace the open continuous screen with 8 separate block panels, in the saved blend.

Usage: blender -b benjamin_harrison_hall.blend --python fix_breeze_screen.py
"""
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "second_pass", "scripts"))
from harr_core import MeshBuilder
from harr_exterior import _build_screen_panels

obj = bpy.data.objects["HARR_Exterior_Architecture"]
assert "HARR_SlotBlue" not in bpy.data.materials, "screen fix already applied"
names = [m.name for m in obj.data.materials]
concrete = names.index("HARR_BreezeConcrete")
teal = names.index("HARR_DarkTealSteel")

# remove the old blocks, and the teal mullions that stood in front of the recessed wall
bm = bmesh.new()
bm.from_mesh(obj.data)
old = [f for f in bm.faces
       if f.material_index == concrete
       or (f.material_index == teal and f.calc_center_median().x > 28.85)]
bmesh.ops.delete(bm, geom=old, context="FACES")
bm.to_mesh(obj.data)
bm.free()
print("removed faces", len(old))

rgb = (0.50, 0.46, 0.37, 1.0)
m = bpy.data.materials["HARR_BreezeConcrete"]
m.diffuse_color = rgb
bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["Base Color"].default_value = rgb
bsdf.inputs["Roughness"].default_value = 0.82

blue = bpy.data.materials.new("HARR_SlotBlue")
blue.use_nodes = True
blue.diffuse_color = (0.018, 0.075, 0.125, 1.0)
bsdf = next(n for n in blue.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["Base Color"].default_value = blue.diffuse_color
bsdf.inputs["Roughness"].default_value = 0.30
bsdf.inputs["Metallic"].default_value = 0.10

mb = MeshBuilder("HARR_ScreenPanels")
_build_screen_panels(mb)
part = mb.to_object({m.name: m for m in bpy.data.materials}, obj.users_collection[0])
part.parent = obj.parent
part.matrix_world = obj.matrix_world.copy()
with bpy.context.temp_override(active_object=obj, selected_editable_objects=[obj, part],
                               selected_objects=[obj, part], object=obj):
    bpy.ops.object.join()
print("faces now", len(obj.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, compress=True)
