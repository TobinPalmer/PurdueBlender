"""Render independent Mann views and inspect the exact asset before rendering.

Run with Blender -b <asset> --python review_views.py -- <path to sp_render.py>.
"""

import hashlib
import json
import runpy
import sys
from pathlib import Path

import bpy
from mathutils import Vector


out = Path(__file__).parent
renderer = runpy.run_path(sys.argv[sys.argv.index("--") + 1])
asset = Path(bpy.data.filepath)
collection = bpy.data.collections["Asset_massing_mann_hall_2b4ebda"]
root = collection.objects["AssetRoot_massing_mann_hall_2b4ebda"]
asset_objects = list(collection.all_objects)
meshes = [obj for obj in asset_objects if obj.type == "MESH"]
minimum, maximum = renderer["world_bounds"](asset_objects)
asset_hash = hashlib.sha256(asset.read_bytes()).hexdigest()
inspection = {
    "asset_sha256": asset_hash,
    "blender_version": bpy.app.version_string,
    "saved_version": bpy.data.version,
    "active_scene": bpy.context.scene.name,
    "named_scene_contains_export": collection in bpy.context.scene.collection.children_recursive,
    "export_collection": collection.name,
    "objects": len(asset_objects),
    "mesh_objects": len(meshes),
    "external_libraries": [item.filepath for item in bpy.data.libraries],
    "packed_images": {item.name: {"file": item.filepath, "packed_paths": [p.filepath for p in item.packed_files]}
                      for item in bpy.data.images if item.packed_file},
    "external_image_files": [item.filepath for item in bpy.data.images
                             if item.filepath and not item.packed_file and item.source in {"FILE", "MOVIE", "SEQUENCE", "TILED"}],
    "meshes_without_materials": [obj.name for obj in meshes if not obj.material_slots],
    "asset_root_world_matrix": [list(row) for row in root.matrix_world],
    "evaluated_mesh_bounds_m": [list(minimum), list(maximum)],
}
(out / "reopen.json").write_text(json.dumps(inspection, indent=2) + "\n", encoding="utf-8")

scene = renderer["setup_scene"](850)
scene.cycles.samples = 5
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 90
scene.view_settings.view_transform = "AgX"
renderer["add_ground"](minimum, maximum)
center = (minimum + maximum) / 2
sx, sy, sz = maximum - minimum
width = max(sx, sy)
views = {}
for name, (x, y) in {"north": (0, 1), "east": (1, 0), "south": (0, -1), "west": (-1, 0)}.items():
    span = sx if x == 0 else sy
    views[name] = ((center.x + x * width, center.y + y * width, 6.5), (center.x, center.y, 6.5),
                   0, 0.15, span * 1.16, (900, 480))
for name, (x, y) in {"northeast": (1, 1), "northwest": (-1, 1), "southeast": (1, -1), "southwest": (-1, -1)}.items():
    views[name] = ((center.x + x * 47.0, center.y + y * 47.0, 23.0), (center.x, center.y, 6.8), 31,
                   0.15, None, (930, 540))
views["roof"] = ((center.x, center.y, 110.0), (center.x, center.y, 0), 0, 0.15, width * 1.10, (720, 930))
for name, location, target, lens, exposure in (
    ("rotunda", (-766.7, -475.2, 1.7), (-762.4, -473.8, 8.7), 17, 1.2),
    ("nw_stair", (-771.5, -469.7, 1.75), (-776.7, -466.5, 3.9), 19, 1.1),
    ("mezzanine", (-770.35, -480.35, 6.2), (-767.5, -468.3, 6.5), 19, 1.05),
    ("elevator_pod", (-762.2, -469.4, 1.78), (-765.8, -476.9, 2.05), 21, 1.2),
    ("new_landing_from_door", (-760.17, -473.52, 6.13), (-760.59, -478.45, 5.40), 16, 1.05),
    ("new_landing_from_bridge", (-761.35, -478.95, 6.15), (-759.78, -473.50, 5.85), 17, 1.05),
    ("north_ribbon", (-739.0, -438.0, 2.25), (-756.0, -458.0, 3.9), 30, 0.15),
    ("cornice_curtainwall", (-795.0, -445.0, 3.2), (-773.0, -465.0, 5.2), 25, 0.15),
):
    views[name] = (location, target, lens, exposure, None, (760, 540))

args = sys.argv[sys.argv.index("--") + 1:]
selected = args[1].split(",") if len(args) > 1 else list(views)
metadata_path = out / "review_views.json"
previous = json.loads(metadata_path.read_text(encoding="utf-8")) if metadata_path.exists() else {}
camera_metadata = previous.get("views", {}) if previous.get("asset_sha256") == asset_hash else {}
for name in selected:
    location, target, lens, exposure, ortho, resolution = views[name]
    camera = renderer["cam_at"](scene, location, target, lens=lens or 35, ortho=ortho)
    scene.render.resolution_x, scene.render.resolution_y = resolution
    scene.view_settings.exposure = exposure
    scene.render.filepath = str(out / f"{name}.jpg")
    bpy.ops.render.render(write_still=True)
    camera_metadata[name] = {"camera": list(location), "target": list(target), "lens_mm": lens,
                             "exposure": exposure, "resolution_px": resolution, "ortho_scale_m": ortho}
    bpy.data.objects.remove(camera, do_unlink=True)
    metadata_path.write_text(json.dumps({
        "asset_sha256": asset_hash, "blender": bpy.app.version_string, "samples": scene.cycles.samples,
        "views": camera_metadata,
    }, indent=2) + "\n", encoding="utf-8")
