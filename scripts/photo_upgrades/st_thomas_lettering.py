"""Blender --python st_thomas_lettering.py -- NimbusRoman-Bold.otf SOURCE.blend OUTPUT.blend.

North facade. Estimate letter proportions from WBAA's 2017 street photograph.
Convert to local curves so the lettering does not depend on the system font.
"""

import hashlib
import sys
from pathlib import Path

import bpy
from mathutils import Vector

font_path, src, dst = map(Path, sys.argv[-3:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "6b4d53681174b01d14c6d44ede5f7bc5cb01faab476a80c6197d8418505f07f9"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
font = bpy.data.fonts.load(str(font_path))
for label, width, height, z, tracking in [
    ("Main", 5.30, 0.402, 5.62, 1.01),
    ("Sub", 4.76, 0.191, 5.143, 1.13),
]:
    obj = bpy.data.objects["ST_North_Sign_" + label]
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    obj["inscription"] = obj.data.body
    obj.data.font = font
    obj.data.space_character = tracking
    obj.data.bevel_depth = 0.0006
    bpy.ops.object.convert(target="CURVE")
    obj = bpy.context.active_object
    bpy.context.view_layer.update()
    obj.scale.x *= width / obj.dimensions.x
    obj.scale.y *= height / obj.dimensions.y
    bpy.context.view_layer.update()
    center = obj.matrix_world @ (sum((Vector(p) for p in obj.bound_box), Vector()) / 8)
    obj.location.x += 7.35 - center.x
    obj.location.z += z - center.z
    bpy.context.view_layer.update()
    assert (
        abs(obj.dimensions.x - width) < 0.001 and abs(obj.dimensions.y - height) < 0.001
    )
    assert obj.type == "CURVE" and all(s.use_cyclic_u for s in obj.data.splines)
bpy.data.fonts.remove(font)
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
