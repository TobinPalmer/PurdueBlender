"""Blender --python pi_kappa_phi_front.py -- SOURCE.blend OUTPUT.blend.

Compare chapter front views A and C. Retain the procedural stone courses,
the existing dark casings and angle-dependent reflections.
"""

from pathlib import Path
import sys
import hashlib
import bpy

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "977670a82e7082f1b7c1e79089109373b502cd4326b2d770b74e000f4e1ae867"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
walls = bpy.data.objects["PKP_ExtWall_AshlarStone"].data
stone = walls.materials[0].copy()
stone.name = "PKP_ExteriorCoursedStone"
walls.materials[0] = stone
for node in stone.node_tree.nodes:
    if node.type == "TEX_BRICK":
        for key in ("Color1", "Color2"):
            value = node.inputs[key].default_value
            for i, k in enumerate((1.19, 1.115, 1.06)):
                value[i] *= k
stone.diffuse_color = (0.423, 0.336, 0.255, 1)
glass = bpy.data.objects["PKP_ExtTrim_Glass"].data
front = glass.materials[0].copy()
front.name = "PKP_WestWindowGlass"
glass.materials.append(front)
# Keep the transparent shadow path and interior illumination intact.
front.node_tree.nodes["Transparent BSDF"].inputs["Color"].default_value = (
    0.49,
    0.54,
    0.59,
    1,
)
# Limit transmission changes to the front bays, upper windows and dormers.
for p in glass.polygons:
    if p.center.x < 301.6 and -88.6 < p.center.y < -66.6:
        p.material_index = len(glass.materials) - 1
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
