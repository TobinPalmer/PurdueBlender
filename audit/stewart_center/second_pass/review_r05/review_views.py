"""Render independent Stewart views and inspect the exact asset before rendering.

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
collection = bpy.data.collections["Asset_stewart_center"]
root = collection.objects["AssetRoot_stewart_center"]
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
width = max(maximum.x - minimum.x, maximum.y - minimum.y)
views = {}
for name, (x, y) in {"north": (0, 1), "east": (1, 0), "south": (0, -1), "west": (-1, 0)}.items():
    views[name] = ((center.x + x * width, center.y + y * width, 9.5), (center.x, center.y, 9.5), 0,
                   0.0, width * 1.12, (950, 430))
for name, (x, y) in {"northeast": (1, 1), "northwest": (-1, 1), "southeast": (1, -1), "southwest": (-1, -1)}.items():
    views[name] = ((center.x + x * width, center.y + y * width, 57.0), (center.x, center.y, 8.8), 36,
                   0.0, None, (950, 535))
views["roof"] = ((center.x, center.y, 175.0), (center.x, center.y, 0), 0, 0.0, width * 1.12, (900, 800))
views["west_entrance"] = ((-96.0, 18.6, 2.25), (-74.0, 22.0, 5.3), 32, 0.0, None, (850, 540))
views["west_portals"] = ((-101.0, -13.2, 4.1), (-71.0, -11.5, 4.9), 32, 0.0, None, (850, 540))
views["south_pavilion"] = ((48.2, -83.2, 12.5), (34.7, -47.7, 6.4), 27, 0.0, None, (850, 540))
views["plan_level1"] = ((center.x, center.y, 4.6), (center.x, center.y, 0), 0, 1.1, width * 1.10, (850, 680))
for name, location, target, lens, exposure in (
    ("welcome", (46.7, -41.25, 2.8), (50.45, -38.6, 2.1), 19, 1.10),
    ("conference", (54.8, -40.0, 2.8), (57.8, -43.3, 1.88), 21, 1.1),
    ("loeb_house", (-41.2, 21.95, 2.8), (-61.6, 22.4, 5.6), 17, 1.1),
    ("loeb_proscenium", (-62.0, 20.0, 3.4), (-38.5, 22.5, 5.6), 18, 1.1),
    ("west_foyer", (-68.0, -17.8, 2.85), (-57.5, -9.0, 4.9), 17, 1.5),
    ("fowler", (-45.4, -40.1, 2.8), (-65.5, -40.5, 3.7), 16, 1.6),
    ("hsse", (-50.0, -24.7, 2.8), (-27.4, -10.5, 2.0), 16, 1.4),
    ("theatre", (28.55, -9.7, 2.9), (12.7, -12.5, 2.5), 16, 1.4),
    ("admissions", (-26.8, -44.7, 2.7), (8.0, -36.5, 2.7), 16, 1.3),
):
    views[name] = (location, target, lens, exposure, None, (760, 490))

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
