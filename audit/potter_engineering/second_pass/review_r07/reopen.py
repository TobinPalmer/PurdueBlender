"""Inspect the exact library from a fresh background Blender process."""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import bpy


asset = Path(bpy.data.filepath)
collection = bpy.data.collections["Asset_potter_engineering"]
root = collection.objects["AssetRoot_potter_engineering"]
scene = bpy.data.scenes["Building_potter_engineering"]
mesh_objects = [obj for obj in collection.all_objects if obj.type == "MESH"]
depsgraph = bpy.context.evaluated_depsgraph_get()
bounds = [[float("inf"), float("-inf")] for axis in range(3)]
for obj in mesh_objects:
    evaluated = obj.evaluated_get(depsgraph)
    for vertex in evaluated.data.vertices:
        point = evaluated.matrix_world @ vertex.co
        for axis in range(3):
            bounds[axis][0] = min(bounds[axis][0], point[axis])
            bounds[axis][1] = max(bounds[axis][1], point[axis])

window_rows = {}
for face in ("North", "East", "South", "West", "SouthProj_Strip", "Tower_NE", "Tower_SE"):
    suffix = "Slot_Glass" if face.startswith("Tower") else "Window_Glass"
    glass = collection.all_objects.get(f"POTR_SP_Ext_{face}_{suffix}")
    rows = Counter()
    if glass is not None:
        for polygon in glass.data.polygons:
            points = [glass.matrix_world @ glass.data.vertices[index].co for index in polygon.vertices]
            z = sum(point.z for point in points) / len(points)
            if z < 4.5:
                continue
            span = [max(point[axis] for point in points) - min(point[axis] for point in points) for axis in range(3)]
            rows[round(z, 3), round(max(span[:2]), 3), round(span[2], 3)] += 1
    window_rows[face] = [{"center_z_m": z, "width_m": w, "height_m": h, "pane_count": count}
                         for (z, w, h), count in sorted(rows.items())]

ramp = collection.all_objects["POTR_SP_Ext_South_Terrace_Ramp"]
projection = collection.all_objects["POTR_SP_Ext_SouthProj_East_Brick_Wall"]
ramp_min_x = min((ramp.matrix_world @ v.co).x for v in ramp.data.vertices)
wall_max_x = max((projection.matrix_world @ v.co).x for v in projection.data.vertices)

data = {
    "asset_sha256": hashlib.sha256(asset.read_bytes()).hexdigest(),
    "blender_version": bpy.app.version_string,
    "saved_version": bpy.data.version,
    "active_scene": bpy.context.scene.name,
    "named_scene_contains_export": collection in scene.collection.children_recursive,
    "export_collection": collection.name,
    "objects": len(collection.all_objects),
    "mesh_objects": len(mesh_objects),
    "external_libraries": [library.filepath for library in bpy.data.libraries],
    "external_image_files": [
        image.filepath for image in bpy.data.images
        if image.filepath and not image.packed_file and image.source in {"FILE", "MOVIE", "SEQUENCE", "TILED"}
    ],
    "meshes_without_materials": [obj.name for obj in mesh_objects if not obj.material_slots],
    "asset_root_world_matrix": [list(row) for row in root.matrix_world],
    "evaluated_mesh_bounds_m": [[round(value, 4) for value in axis] for axis in bounds],
    "upper_glass_faces_by_row": window_rows,
    "south_ramp_separation_m": {
        "ramp_min_x": round(ramp_min_x, 4),
        "brick_projection_max_x": round(wall_max_x, 4),
        "x_gap": round(ramp_min_x - wall_max_x, 4),
    },
}
output = Path(sys.argv[sys.argv.index("--") + 1])
output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
