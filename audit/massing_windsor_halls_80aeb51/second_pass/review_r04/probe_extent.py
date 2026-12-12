"""Independently record saved Windsor shell, roof and packing evidence."""
import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Vector

scene = bpy.context.scene
collection = bpy.data.collections["Asset_massing_windsor_halls_80aeb51"]
measures = {}
for ob in collection.all_objects:
    if ob.type != "MESH":
        continue
    points = [ob.matrix_world @ Vector(corner) for corner in ob.bound_box]
    measures[ob.name] = [[round(func(p[i] for p in points), 3) for i in range(3)]
                         for func in (min, max)]
out = {
    "asset_sha256": hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
    "mesh_bounds_local": measures,
    "packed_images": [image.name for image in bpy.data.images if image.packed_file],
    "unpacked_files": [image.filepath for image in bpy.data.images if image.source == "FILE" and not image.packed_file],
    "cameras": len(bpy.data.cameras), "fonts": len(bpy.data.fonts),
}
Path(__file__).with_name("extent_probe.json").write_text(json.dumps(out, indent=2) + "\n")
high_trim = {}
trim = collection.objects["Windsor_Limestone_Trim_Signage"]
for face in trim.data.polygons:
    points = [trim.matrix_world @ trim.data.vertices[index].co for index in face.vertices]
    height = max(v.z for v in points)
    if height <= 19.48:
        continue
    material = trim.data.materials[face.material_index].name
    summary = high_trim.setdefault(material, {"face_count": 0, "max_m": 0, "examples": []})
    summary["face_count"] += 1
    summary["max_m"] = max(summary["max_m"], round(height, 3))
    if len(summary["examples"]) < 12:
        summary["examples"].append([round(x, 3) for x in max(points, key=lambda point: point.z)])
out["trim_above_residence_lidar_max"] = high_trim
Path(__file__).with_name("extent_probe.json").write_text(json.dumps(out, indent=2) + "\n")
