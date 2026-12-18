"""Reduce the coarse brick value variation on the documented end wall."""

import hashlib
import sys
from pathlib import Path

import bpy

src, dst = map(Path, sys.argv[-2:])
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "02b7bb8900a72deb954ca093e56b3bd318003e881a37072002cf937f9c5ec6be"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
m = bpy.data.materials["RAIL2 | Brick running bond"]
r = next(n for n in m.node_tree.nodes if n.type == "VALTORGB").color_ramp
for e in r.elements:
    v = 0.12 + (e.color[0] - 0.0909) / (0.3405 - 0.0909) * 0.14
    e.color = (v, v * 0.32, v * 0.23, 1)
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
