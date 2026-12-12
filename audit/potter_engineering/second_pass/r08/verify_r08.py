"""Verify the saved r08 library opened by Blender and print its asset record."""

import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Matrix


path = Path(bpy.data.filepath)
collection = bpy.data.collections["Asset_potter_engineering"]
root = collection.objects["AssetRoot_potter_engineering"]
services = [obj for obj in collection.all_objects if obj.name.startswith("POTR_r08_254_")]
external_images = [
    image.filepath for image in bpy.data.images
    if image.source == "FILE" and image.filepath and not image.packed_file
]

assert root.type == "EMPTY" and root.matrix_world == Matrix.Identity(4)
assert len(services) == 10
assert all(obj.type == "MESH" and obj.data.materials for obj in services)
assert not bpy.data.libraries and not external_images
with path.open("rb") as file:
    digest = hashlib.file_digest(file, "sha256").hexdigest()

print(json.dumps({
    "asset_path": f"modular/buildings/{path.name}",
    "sha256": digest,
    "blender": bpy.app.version_string,
    "collection": collection.name,
    "collection_objects": len(collection.all_objects),
    "added": sorted(obj.name for obj in services),
    "external_libraries": len(bpy.data.libraries),
    "external_images": external_images,
    "root": root.name,
    "root_matrix": [list(row) for row in root.matrix_world],
}, indent=2))
