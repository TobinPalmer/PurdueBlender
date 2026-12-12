"""Independently reopen the saved Lambertus asset and inspect targeted views."""
import hashlib
import json
import math
from pathlib import Path

import bpy
from mathutils import Vector


out = Path(__file__).parent
source = Path(bpy.data.filepath)
scene = bpy.context.scene
collection = bpy.data.collections["Asset_lambertus_hall"]
bpy.context.view_layer.update()
mesh_objects = [ob for ob in collection.all_objects if ob.type == "MESH" and not ob.hide_render]
world_bounds = [ob.matrix_world @ Vector(corner) for ob in mesh_objects for corner in ob.bound_box]
def extent(points):
    return [[min(p[i] for p in points) for i in range(3)],
            [max(p[i] for p in points) for i in range(3)]]
def probe(x, y, z):
    hit, _, _, _, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(), Vector((x, y, z + 0.1)),
        Vector((0, 0, -1)), distance=0.22)
    return obj.name if hit else None

inspection = {
    "asset_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "blender": bpy.app.version_string,
    "scene": scene.name,
    "collection": collection.name,
    "objects": len(collection.all_objects),
    "bounds": extent(world_bounds),
    "root_transforms": {ob.name: [list(row) for row in ob.matrix_world] for ob in collection.objects if ob.parent is None},
    "linked_libraries": [lib.filepath for lib in bpy.data.libraries],
    "external_images": [img.filepath for img in bpy.data.images if img.source == 'FILE' and not img.packed_file],
    "catwalk_objects": [ob.name for ob in collection.all_objects if "catwalk" in ob.name.lower()],
    "west_recess_slab_checks": [
        {"xyz": [x, y, z], "hit": probe(x, y, z)}
        for x in (-2.6, -1.8) for y in (-13, -12.5, -12) for z in (8.4, 12.4, 16.2)
    ],
    "lights": {ob.name: ob.data.energy for ob in collection.all_objects if ob.type == "LIGHT"},
}
(out / "fresh_open.json").write_text(json.dumps(inspection, indent=2))

