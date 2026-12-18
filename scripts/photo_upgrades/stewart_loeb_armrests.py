"""Improve Loeb seat arm definition using the dark arm finish shown in source D."""

import hashlib
import sys
from pathlib import Path

import bpy

src, dst = map(Path, sys.argv[-2:])
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "8d4f3b87f73046d0cf8eb634748f52b9360818809178f1dfb73f75708d6c1c81"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
mat = bpy.data.materials["Loeb | rubbed cherry"]
mat.diffuse_color = (0.025, 0.028, 0.03, 1.0)
if mat.use_nodes:
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.025, 0.028, 0.03, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.32
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
