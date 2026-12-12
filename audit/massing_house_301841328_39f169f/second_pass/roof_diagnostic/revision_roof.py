"""Scoped r01 roof material revision. Run Blender 5.3 with --python revision_roof.py."""

import bpy, math, hashlib
from pathlib import Path
import sys
from mathutils import Vector

D = Path(__file__).resolve().parent
base, candidate = (Path(arg).resolve() for arg in sys.argv[sys.argv.index("--") + 1 :])
if base == candidate:
    raise ValueError("Use a separate diagnostic output path.")
assert (
    hashlib.sha256(base.read_bytes()).hexdigest()
    == "a47b46f38f6098e4a24cc9bf478531bbd5e9a359ee68d607d7e76da406021dea"
)
bpy.ops.wm.open_mainfile(filepath=str(base))
m = bpy.data.materials["TC_Roof_Shingle"]
mix = m.node_tree.nodes["Mix"]
assert abs(mix.inputs[0].default_value - 0.16) < 0.001
# Source image316 shows dark charcoal roof. Reduce color noise's lightening contribution,
# retaining shingle texture and the existing roughness map (0.72–0.92).
mix.inputs[0].default_value = 0.03
bpy.ops.wm.save_as_mainfile(filepath=str(candidate))
print("CANDIDATE SHA256", hashlib.sha256(candidate.read_bytes()).hexdigest())
