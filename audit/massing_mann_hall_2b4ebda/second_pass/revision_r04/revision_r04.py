"""Incremental r03 patch. Run Blender 5.3 on exact r03, -- output path, carpet path."""

import bpy, sys, hashlib
from pathlib import Path

args = sys.argv[sys.argv.index("--") + 1 :]
out, texture = args
assert (
    hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
    == "93809e79ddf51e46b13df4d979af58fa493d566af3db67c6f80bae3f6c1b5324"
)
mat = bpy.data.materials["Tex_F2_Geo_Carpet"]
node = next(n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE")
img = bpy.data.images.load(texture, check_existing=False)
img.name = "MANN_R04_F2_Carpet"
img.pack()
img.filepath = "//textures/MANN_R04_F2_Carpet.png"
node.image = img
# P01/P02 compared with neutral renders: temper brick brightness conservatively;
# illumination differs, so this is a visual estimate rather than color measurement.
brick = bpy.data.materials["MANN_Brick_Red"]
node = next(n for n in brick.node_tree.nodes if n.type == "TEX_BRICK")
for key in ("Color1", "Color2", "Mortar"):
    c = node.inputs[key].default_value
    for i in range(3):
        c[i] *= 0.78
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
