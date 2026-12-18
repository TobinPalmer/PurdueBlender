"""Blender --python st_thomas_daylight.py -- SOURCE.blend OUTPUT.blend.

Approximate the diffuse west panes visible in the Heather Corbin nave photo."""

import hashlib
import sys
from pathlib import Path

import bpy

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "bb22ae4f755a4ab0d5752d51108b58c97196f53be172063b9848be33b2099d9d"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
o = bpy.data.objects["ST West nave pale glazing and plaster reveals"]
panes = [p for p in o.data.polygons if p.material_index in (6, 7, 8)]
assert len(panes) == 36
for i, rgb in enumerate(
    ((0.92, 0.948, 0.965), (0.94, 0.96, 0.97), (0.91, 0.935, 0.95)), 6
):
    mat = o.data.materials[i].copy()
    mat.name = f"ST_West_Frosted_{i - 6}"
    mat.diffuse_color = (*rgb, 1)
    tree = mat.node_tree
    diffuse = tree.nodes["Translucent BSDF"]
    diffuse.inputs["Color"].default_value = mat.diffuse_color
    shader = tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = 0.36
    # Diffuse transmission at normal incidence, stronger reflection at grazing angles.
    fresnel = tree.nodes.new("ShaderNodeFresnel")
    fresnel.location = (-420, 300)
    fresnel.inputs["IOR"].default_value = 1.51
    mix = tree.nodes["Mix Shader"]
    assert mix.inputs[1].links[0].from_node == diffuse
    tree.links.new(fresnel.outputs[0], mix.inputs[0])
    o.data.materials[i] = mat
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
