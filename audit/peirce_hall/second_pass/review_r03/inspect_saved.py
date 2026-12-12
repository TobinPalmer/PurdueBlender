"""Inspect the saved Peirce Hall asset in Blender background mode."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import re

import bpy
from mathutils import Vector

KEY_FEATURES = re.compile(
    r"floor plate|slab|roof|parapet|assetroot|mural|lounge|shelter|171\b|277\b|"
    r"1H01|1S01|elevator|east exit|projection|projs|projw|ceiling",
    re.IGNORECASE,
)


def bounds(obj):
    points = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    return [[round(fn(point[axis] for point in points), 4) for axis in range(3)]
            for fn in (min, max)]


def main():
    asset = bpy.data.collections["Asset_peirce_hall"]
    meshes = [obj for obj in asset.all_objects if obj.type == "MESH"]
    boxes = [bounds(obj) for obj in meshes if not obj.hide_render]
    root = bpy.data.objects.get("AssetRoot_peirce_hall")
    filepath = Path(bpy.data.filepath)
    with filepath.open("rb") as opened_file:
        sha256 = hashlib.file_digest(opened_file, "sha256").hexdigest()
    data = {
        "filepath": str(filepath),
        "sha256": sha256,
        "blender_version": bpy.app.version_string,
        "scene_names": sorted(s.name for s in bpy.data.scenes),
        "asset_collection": asset.name,
        "asset_child_collections": {c.name: len(c.all_objects) for c in asset.children},
        "asset_reachable_from_scene": asset in bpy.context.scene.collection.children_recursive,
        "object_types": Counter(obj.type for obj in asset.all_objects),
        "render_bounds": [[fn(box[i][j] for box in boxes) for j in range(3)]
                          for i, fn in enumerate((min, max))],
        "hidden_mesh_count": sum(obj.hide_render for obj in meshes),
        "root_location": list(root.location) if root else None,
        "root_scale": list(root.scale) if root else None,
        "libraries": sorted(library.filepath for library in bpy.data.libraries),
        "unpacked_images": sorted(img.filepath for img in bpy.data.images
                                  if img.source in {"FILE", "TILED", "SEQUENCE", "MOVIE"}
                                  and not img.packed_file),
        "features": {
            obj.name: {"bounds": bounds(obj), "hidden": obj.hide_render}
            for obj in sorted(meshes, key=lambda obj: obj.name)
            if KEY_FEATURES.search(obj.name)
        },
    }
    print("PEIRCE_REOPEN_JSON", json.dumps(data))


if __name__ == "__main__":
    main()
