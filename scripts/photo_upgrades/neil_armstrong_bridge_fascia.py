"""Match Armstrong lobby bridge fascia to the documented concrete and glass assembly."""

import hashlib
import sys
from pathlib import Path

import bpy

src, dst = map(Path, sys.argv[-2:])
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "0981b3ac7934697b5b3d4178512548b1f68b35e5f93def3ce3e2d88475d5974f"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
mat = bpy.data.materials.get("ARMS_Concrete_Fascia") or bpy.data.materials.new(
    "ARMS_Concrete_Fascia"
)
mat.diffuse_color = (0.34, 0.36, 0.36, 1)
mat.use_nodes = True
bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["Base Color"].default_value = (0.34, 0.36, 0.36, 1)
bsdf.inputs["Roughness"].default_value = 0.78
# Source E shows continuous transparent panels with slender metal uprights.
# The panel spacing and finish are estimates within the existing rail spans.
glass = bpy.data.materials.new("ARMS_NW_laminated_glass")
glass.diffuse_color = (0.65, 0.81, 0.84, 0.2)
glass.use_nodes = True
nodes = glass.node_tree.nodes
links = glass.node_tree.links
surface = nodes.get("Principled BSDF")
surface.inputs["Base Color"].default_value = (0.53, 0.68, 0.72, 1)
surface.inputs["Roughness"].default_value = 0.12
clear = nodes.new("ShaderNodeBsdfTransparent")
clear.inputs[0].default_value = (0.94, 0.98, 0.99, 1)
mix = nodes.new("ShaderNodeMixShader")
mix.inputs[0].default_value = 0.84
links.new(surface.outputs[0], mix.inputs[1])
links.new(clear.outputs[0], mix.inputs[2])
links.new(mix.outputs[0], nodes.get("Material Output").inputs[0])
for level, count in [(2, 7), (3, 8)]:
    prefix = f"ARMS_Balcony_Level{level}_"
    slab = bpy.data.objects[prefix + "Slab"]
    rail = bpy.data.objects[prefix + "GlassRail"]
    cap = bpy.data.objects[prefix + "Handrail"]
    slab.data.materials[0] = mat
    rail.data.materials[0] = glass
    cap.scale.z *= 0.625
    cap.scale.y *= 0.7
    width = rail.dimensions.x
    for i in range(count + 1):
        post = cap.copy()
        post.data = cap.data.copy()
        post.name = prefix + f"Mullion_{i:02}"
        cap.users_collection[0].objects.link(post)
        post.scale.x *= 0.032 / width
        post.scale.y *= 0.072 / 0.056
        post.scale.z *= 0.875 / 0.05
        post.location.x += (width - 0.032) * (i / count - 0.5)
        post.location.z -= 0.4625
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
