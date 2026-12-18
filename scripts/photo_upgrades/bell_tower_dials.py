"""Blender --python bell_tower_dials.py -- SOURCE.blend OUTPUT.blend.

Use the 2024 Commons photograph for the visible bezel width and Purdue
Alumnus for weathering. Dimensions and color variation are visual estimates.
"""

import hashlib
import re
import sys
from pathlib import Path

import bpy
from mathutils import Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert hashlib.sha256(src.read_bytes()).hexdigest() == (
    "50b9708e7a43f67749f1f79186cce69666e116de376f85a681392958b444ba8b"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
objects = bpy.context.scene.objects
for side in range(4):
    # Keep the housing and minute track fixed. Give the larger dial a
    # 13 mm overlap behind the new inner edge so the seat remains closed.
    for part, old, new in (
        ("OuterBezel", 1.01, 1.034),
        ("BacklitIvoryDial", 1.03, 1.047),
    ):
        mesh = objects[f"Clock_S{side}_{part}"].data
        assert mesh.users == 1
        changed = 0
        for vertex in mesh.vertices:
            p = vertex.co
            axis = side % 2
            delta = Vector((p[axis], p.z - 33.78))
            if abs(delta.length - old) < 0.0001:
                delta.length = new
                p[axis], p.z = delta.x, 33.78 + delta.y
                changed += 1
        assert changed == 128
        mesh.update()
        assert not mesh.validate()


def weather(shell, phase):
    # The castings share their old material with the clappers. Assign
    # independent surface variation only to each visible bell body.
    mat = shell.data.materials[0].copy()
    mat.name = shell.name + "_WeatheredBronze"
    shell.data.materials[0] = mat
    tree = mat.node_tree
    nodes, link = tree.nodes, tree.links.new
    bsdf = nodes["Principled BSDF"]
    original = bsdf.inputs["Base Color"].links[0].from_socket
    coord = nodes["Texture Coordinate"].outputs["Object"]

    def node(kind, x, y):
        n = nodes.new("ShaderNode" + kind)
        n.location = (x, y)
        return n

    scale = node("VectorMath", -1100, -710)
    scale.operation = "MULTIPLY"
    scale.inputs[1].default_value = (1, 1, 0.58)
    link(coord, scale.inputs[0])
    noise = node("TexNoise", -860, -710)
    noise.noise_dimensions = "4D"
    noise.inputs["W"].default_value = phase
    noise.inputs["Scale"].default_value = 15
    noise.inputs["Detail"].default_value = 6
    noise.inputs["Roughness"].default_value = 0.68
    link(scale.outputs[0], noise.inputs["Vector"])
    ramp = node("ValToRGB", -620, -710)
    for stop, position, color in zip(
        ramp.color_ramp.elements,
        (0.35, 0.65),
        ((0.029, 0.035, 0.039, 1), (0.185, 0.225, 0.231, 1)),
    ):
        stop.position = position
        stop.color = color
    link(noise.outputs["Fac"], ramp.inputs["Fac"])
    mix = node("MixRGB", -270, -630)
    mix.inputs[0].default_value = 0.64
    link(original, mix.inputs[1])
    link(ramp.outputs["Color"], mix.inputs[2])
    link(mix.outputs[0], bsdf.inputs["Base Color"])
    grain = node("TexNoise", -810, -1050)
    grain.inputs["Scale"].default_value = 265
    grain.inputs["Detail"].default_value = 3
    link(coord, grain.inputs["Vector"])
    bump = node("Bump", -310, -1000)
    bump.inputs["Strength"].default_value = 0.38
    bump.inputs["Distance"].default_value = 0.0018
    link(grain.outputs["Fac"], bump.inputs["Height"])
    link(nodes["Bump"].outputs["Normal"], bump.inputs["Normal"])
    link(bump.outputs["Normal"], bsdf.inputs["Normal"])
    rough = node("MapRange", -540, -1080)
    rough.inputs["To Min"].default_value = 0.33
    rough.inputs["To Max"].default_value = 0.65
    link(noise.outputs["Fac"], rough.inputs["Value"])
    link(rough.outputs[0], bsdf.inputs["Roughness"])


bells = sorted(
    (o for o in objects if re.fullmatch(r"Heavilon_Bell_\d_\d+lb", o.name)),
    key=lambda o: o.name,
)
assert len(bells) == 4
for i, bell in enumerate(bells):
    weather(bell, i * 2.73)
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
