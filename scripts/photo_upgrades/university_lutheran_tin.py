"""Reconstruct the café tin relief from the ceiling crop in cc_lutheran_4.

The larger joints span four stamped squares. The motif and absolute pitch
are estimates. Store the height and seam masks in the library itself.
"""

import hashlib
import sys
from pathlib import Path

import bpy
import numpy as np

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "3ff60d261fb5190a2d0b44f23c19d3396c56456369651e1b3bb67446afc97e1b"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
mesh = bpy.data.objects["ULu_Interior_Floor1_FuelCafe"].data
mat = bpy.data.materials["ULu_Cafe_Pressed_Tin"]
assert mat.users == 1
assert {
    p.index
    for p in mesh.polygons
    if mesh.materials[p.material_index] == mat and p.normal.z < -0.99
} == {142, 148}


def ridge(distance, width):
    return np.exp(-((distance / width) ** 2))


# Wrap a single panel at pixel centers, using mirror symmetry in each corner.
size = 1024
a = (np.arange(size, dtype=np.float32) + 0.5) / size
u, v = np.meshgrid(a, a)
x, y = (np.abs((t * 4 + 0.5) % 1 - 0.5) for t in (u, v))
joint = np.minimum.reduce([u, v, 1 - u, 1 - v])
edge = np.minimum(x, y)
r = np.hypot(x, y)
angle = np.arctan2(y, x)
height = 0.36 + 0.13 * ridge(r - 0.405, 0.018) + 0.095 * ridge(r - 0.447, 0.012)
# Paired leaf ribs around each crossing, central diamond and beaded border.
for theta in (0.43, 1.14):
    across = x * np.cos(theta) + y * np.sin(theta)
    lateral = y * np.cos(theta) - x * np.sin(theta)
    leaf = np.hypot((across - 0.226) / 0.118, lateral / 0.052)
    height += 0.16 * ridge(leaf - 0.9, 0.20) + 0.10 * ridge(leaf, 0.65)
height += 0.12 * ridge(r - 0.301 - 0.036 * np.cos(4 * angle), 0.014)
height += 0.115 * ridge(np.abs(x - 0.5) + np.abs(y - 0.5) - 0.225, 0.022)
height += 0.14 * ridge(np.hypot(x - 0.5, y - 0.5), 0.071)
height += 0.15 * ridge(r - 0.488, 0.018) * (0.5 + 0.5 * np.cos(40 * angle))
height += 0.18 * ridge(edge - 0.026, 0.013) - 0.12 * ridge(edge, 0.012)
seam = ridge(joint, 0.0048)
height = height * (1 - 0.83 * seam)
pixels = np.stack((height, seam, np.zeros_like(u), np.ones_like(u)), axis=2)
assert np.isfinite(pixels).all() and pixels.min() >= 0 and pixels.max() <= 1
image = bpy.data.images.new("ULu_Cafe_TinStamp", width=size, height=size, alpha=False)
image.colorspace_settings.name = "Non-Color"
image.pixels.foreach_set(pixels.ravel())
image.update()
image.pack()

tree = mat.node_tree
nodes = tree.nodes
for name in ("Color Ramp", "Voronoi Texture"):
    nodes.remove(nodes[name])


def node(kind, x, y):
    n = nodes.new("ShaderNode" + kind)
    n.location = (x, y)
    return n


link = tree.links.new
coords = nodes["Texture Coordinate"]
mapping = node("VectorMath", -1130, -450)
mapping.operation = "SCALE"
mapping.inputs["Scale"].default_value = 1 / 0.60
link(coords.outputs["UV"], mapping.inputs[0])
tex = node("TexImage", -900, -450)
tex.image = image
tex.extension = "REPEAT"
link(mapping.outputs[0], tex.inputs["Vector"])
channels = node("SeparateColor", -580, -450)
link(tex.outputs[0], channels.inputs[0])
bump = nodes["Bump"]
bump.inputs["Strength"].default_value = 0.36
bump.inputs["Distance"].default_value = 0.008
link(channels.outputs[0], bump.inputs["Height"])
brick = nodes["Brick Texture"]
link(coords.outputs["UV"], brick.inputs["Vector"])
brick.inputs["Scale"].default_value = 0.5 / 0.15
brick.inputs["Mortar Size"].default_value = 0.006
mix = node("MixRGB", -225, 270)
mix.inputs[2].default_value = (0.035, 0.026, 0.016, 1)
link(channels.outputs[1], mix.inputs[0])
link(brick.outputs["Color"], mix.inputs[1])
link(mix.outputs[0], nodes["Principled BSDF"].inputs["Base Color"])
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
