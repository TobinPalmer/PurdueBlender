"""Blender --python bell_tower_masonry.py -- SOURCE.blend OUTPUT.blend.

Purdue base arch photograph. Estimate runoff on the pavilion only.
Object coordinates keep the grain aligned vertically across individual courses.
"""

import hashlib
import sys
from pathlib import Path

import bpy

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "ec22d6730e044eddf9f08de95a7302f6945d1605e5e84348c4e723dd43291c77"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)


def weather(source, label, strength, gain):
    mat = source.copy()
    mat.name = "Bell_Pavilion_" + label
    tree = mat.node_tree
    shader = tree.nodes["Principled BSDF"]
    color = shader.inputs["Base Color"]
    original = color.links[0].from_socket
    link = tree.links.new

    def node(kind, x, y):
        n = tree.nodes.new("ShaderNode" + kind)
        n.location = shader.location + type(shader.location)((x, y))
        return n

    coord = node("TexCoord", -1450, 920)
    stretch = node("VectorMath", -1210, 920)
    stretch.operation = "MULTIPLY"
    stretch.inputs[1].default_value = (23, 23, 0.98)
    link(coord.outputs["Object"], stretch.inputs[0])
    noise = node("TexNoise", -990, 920)
    noise.inputs["Scale"].default_value = 1
    noise.inputs["Detail"].default_value = 3.5
    link(stretch.outputs[0], noise.inputs[0])
    bands = node("MapRange", -760, 920)
    link(noise.outputs["Fac"], bands.inputs[0])
    for i, value in enumerate((0.47, 0.69, 0, strength), 1):
        bands.inputs[i].default_value = value

    # Each projecting edge casts a short, irregular stain down the face.
    height = node("SeparateXYZ", -990, 530)
    link(coord.outputs["Generated"], height.inputs[0])
    fade = node("MapRange", -760, 530)
    link(height.outputs["Z"], fade.inputs[0])
    fade.inputs["To Min"].default_value = 0.22
    factor = node("Math", -540, 810)
    factor.operation = "MULTIPLY"
    link(fade.outputs[0], factor.inputs[0])
    link(bands.outputs[0], factor.inputs[1])
    tint = node("MixRGB", -320, 810)
    tint.blend_type = "MIX"
    link(factor.outputs[0], tint.inputs[0])
    tint.inputs[1].default_value = (*gain, 1)
    tint.inputs[2].default_value = (0.26, 0.23, 0.19, 1)
    mix = node("MixRGB", -120, 445)
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1
    link(original, mix.inputs[1])
    link(tint.outputs[0], mix.inputs[2])
    link(mix.outputs[0], color)
    return mat


stone = bpy.data.materials["Bell_Indiana_Limestone"]
granite = bpy.data.materials["Bell_Dark_Granite_Plinth"]
courses = weather(stone, "Courses", 0.32, (1.14, 1.13, 1.10))
cap = weather(stone, "Impost", 0.70, (1, 0.99, 0.96))
feet = weather(granite, "Plinth", 0.49, (1.42, 1.36, 1.26))
for corner in ("WS", "WN", "ES", "EN"):
    for key, mat in [
        ("Granite_Plinth", feet),
        ("Impost_Cap", cap),
        ("Collar_Low", courses),
        ("Collar_High", courses),
        ("Rusticated_Course", courses),
    ]:
        for suffix in ("_1", "_2", "_3", "_4") if key == "Rusticated_Course" else ("",):
            obj = bpy.data.objects[f"Base_{key}_{corner}{suffix}"]
            assert obj.data.users == 1 and obj.active_material == (
                granite if mat == feet else stone
            )
            obj.active_material = mat
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
