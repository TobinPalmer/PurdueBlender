import sys
import bpy, hashlib
from pathlib import Path

base, out = (Path(arg).resolve() for arg in sys.argv[sys.argv.index("--") + 1 :])
if base == out:
    raise ValueError("Use a separate output library.")
assert (
    hashlib.sha256(base.read_bytes()).hexdigest()
    == "a47b46f38f6098e4a24cc9bf478531bbd5e9a359ee68d607d7e76da406021dea"
)
bpy.ops.wm.open_mainfile(filepath=str(base))
p = bpy.data.materials["TC_Roof_Shingle"].node_tree.nodes["Principled BSDF"]
assert abs(p.inputs["Specular IOR Level"].default_value - 0.5) < 1e-6
p.inputs["Specular IOR Level"].default_value = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out), relative_remap=False)
print("SHA256", hashlib.sha256(out.read_bytes()).hexdigest())
