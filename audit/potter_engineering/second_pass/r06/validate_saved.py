"""Verify exported Potter geometry from a fresh Blender background open."""
import hashlib
import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

asset = Path(bpy.data.filepath)
collection = bpy.data.collections["Asset_potter_engineering"]
root = bpy.data.objects["AssetRoot_potter_engineering"]
objects = list(collection.all_objects)
depsgraph = bpy.context.evaluated_depsgraph_get()
bounds = []
bare_meshes = []
for obj in objects:
    if obj.type != "MESH":
        continue
    mesh = obj.evaluated_get(depsgraph)
    bounds.extend(mesh.matrix_world @ Vector(point) for point in mesh.bound_box)
    if not obj.data.materials:
        bare_meshes.append(obj.name)
extents = [[round(min(v[i] for v in bounds), 3), round(max(v[i] for v in bounds), 3)] for i in range(3)]
assert extents == [[0.36, 58.8], [-8.185, 59.372], [0.0, 18.98]], extents
assert root.matrix_world == Matrix.Identity(4)
assert not bpy.data.libraries
assert not bare_meshes
external_images = [image.filepath for image in bpy.data.images if image.source == "FILE" and not image.packed_file]
assert not external_images
assert root["rossen_second_pass_revision"] == "r06"

def glazing_dimensions(obj, horizontal_axis, z_base):
    dimensions = []
    for face in obj.data.polygons:
        coords = [obj.matrix_world @ obj.data.vertices[i].co for i in face.vertices]
        lo, hi = min(p.z for p in coords), max(p.z for p in coords)
        width = max(p[horizontal_axis] for p in coords) - min(p[horizontal_axis] for p in coords)
        if lo > z_base:
            dimensions.append((round(width, 3), round(hi - lo, 3)))
    return dimensions

windows = {}
for name, axis, expected in (("North", 0, 36), ("East", 1, 60), ("South", 0, 28),
                             ("West", 1, 28), ("SouthProj_Strip", 0, 4)):
    dims = glazing_dimensions(bpy.data.objects[f"POTR_SP_Ext_{name}_Window_Glass"], axis, 4.0)
    assert len(dims) == expected and set(dims) == {(0.79, 0.64)}, (name, dims)
    windows[name] = {"clear_glazing_m": [0.79, 0.64], "count": len(dims)}
for name in ("NE", "SE"):
    dims = glazing_dimensions(bpy.data.objects[f"POTR_SP_Ext_Tower_{name}_Slot_Glass"], 1, 4.0)
    assert dims == [(0.42, 1.02), (0.42, 1.02)], (name, dims)
    windows[f"Tower {name}"] = {"clear_glazing_m": [0.42, 1.02], "count": 2}

ramp = bpy.data.objects["POTR_SP_Ext_South_Terrace_Ramp"]
ramp_x_min = min((ramp.matrix_world @ Vector(p)).x for p in ramp.bound_box)
assert ramp_x_min > 25.4, ramp_x_min

report = {
    "asset_path": "modular/buildings/potter_engineering.blend",
    "asset_sha256": hashlib.sha256(asset.read_bytes()).hexdigest(),
    "blender": bpy.app.version_string,
    "scene": bpy.context.scene.name,
    "collection": collection.name,
    "root": root.name,
    "root_transform": [list(row) for row in root.matrix_world],
    "object_count": len(objects),
    "mesh_count": sum(obj.type == "MESH" for obj in objects),
    "bpy_library_count": len(bpy.data.libraries),
    "external_images": external_images,
    "materialless_meshes": bare_meshes,
    "bounds_m": extents,
    "ramp_west_edge_x_m": round(ramp_x_min, 3),
    "walkup_window_glazing": windows,
}
out = Path(sys.argv[sys.argv.index("--") + 1])
out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print("Potter r06 fresh-open verification passed")
