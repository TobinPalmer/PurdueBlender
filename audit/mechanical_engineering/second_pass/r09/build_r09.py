import bpy
import hashlib
from pathlib import Path
import sys

output = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
baseline = Path(bpy.data.filepath).resolve()
if output == baseline:
    raise ValueError("Choose a separate output for r09.")
with baseline.open("rb") as file:
    if (
        hashlib.file_digest(file, "sha256").hexdigest()
        != "6373312ecb0852bad399a8e8e3dd73fd26928e238e5ca7ffc297a62463972070"
    ):
        raise ValueError("Open the frozen r08 library in Blender first.")

obj = bpy.data.objects["ME_SP_Interior_Gatewood_Atrium_carpet"]
mat = obj.data.materials[0].copy()
mat.name = "ME_R09_Atrium_Upper_Carpet"
obj.data.materials.append(mat)
for p in obj.data.polygons:
    if all(abs(obj.data.vertices[i].co.z - 7.9) < 0.002 for i in p.vertices):
        p.material_index = 1
tex = next(n for n in mat.node_tree.nodes if n.type == "TEX_NOISE")
coord = next(n for n in mat.node_tree.nodes if n.type == "TEX_COORD")
links = mat.node_tree.links
for link in list(tex.inputs["Vector"].links):
    links.remove(link)
links.new(coord.outputs["Object"], tex.inputs["Vector"])
tex.inputs["Scale"].default_value = 28.0
ramp = next(n for n in mat.node_tree.nodes if n.type == "VALTORGB")
ramp.color_ramp.elements[0].color = (0.19, 0.185, 0.18, 1)
ramp.color_ramp.elements[1].color = (0.32, 0.31, 0.30, 1)
bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True)
