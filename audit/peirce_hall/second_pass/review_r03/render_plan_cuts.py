"""Fresh-open structural inspection and reproducible review views for Peirce Hall."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

outdir = Path(sys.argv[sys.argv.index("--") + 1])
views = sys.argv[sys.argv.index("--") + 2:]
outdir.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
asset = bpy.data.collections["Asset_peirce_hall"]
root = bpy.data.objects["AssetRoot_peirce_hall"]
meshes = [o for o in asset.all_objects if o.type == "MESH"]
asset_bounds = [o.matrix_world @ Vector(v) for o in meshes for v in o.bound_box]
sha = hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
report = {
    "sha256": sha,
    "blender_version": bpy.app.version_string,
    "objects": len(asset.all_objects),
    "types": dict(Counter(o.type for o in asset.all_objects)),
    "bounds_min": [round(min(p[i] for p in asset_bounds), 4) for i in range(3)],
    "bounds_max": [round(max(p[i] for p in asset_bounds), 4) for i in range(3)],
    "root_identity": all(abs(root.matrix_world[i][j] - float(i == j)) < 1e-6 for i in range(4) for j in range(4)),
    "orphaned_members": [o.name for o in asset.all_objects if o != root and o.parent != root],
    "unmaterialled_meshes": [o.name for o in meshes if not o.data.materials or not all(o.data.materials)],
    "external_libraries": [lib.filepath for lib in bpy.data.libraries],
    "external_images": [i.filepath for i in bpy.data.images if i.filepath and i.source == "FILE" and not i.packed_file],
    "hidden_members": [o.name for o in asset.all_objects if o.hide_render or o.hide_viewport],
}
assert report["root_identity"]
assert report["bounds_min"][2] >= -0.001
for key in ("orphaned_members", "unmaterialled_meshes", "external_libraries", "external_images", "hidden_members"):
    assert not report[key], {key: report[key]}
(outdir / "fresh_open.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
if not views:
    raise SystemExit

for o in scene.objects:
    if o.name not in asset.all_objects:
        o.hide_render = True
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 6
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 7
scene.render.resolution_x = 780
scene.render.resolution_y = 520
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 94
scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = .20
scene.render.film_transparent = False

world = bpy.data.worlds.new("Peirce QA daylight")
world.use_nodes = True
world.node_tree.nodes.get("Background").inputs[0].default_value = (.57, .66, .82, 1)
world.node_tree.nodes.get("Background").inputs[1].default_value = .47
scene.world = world
sun_data = bpy.data.lights.new("QA sunlight", "SUN")
sun_data.energy = 2.35
sun_data.angle = .10
sun = bpy.data.objects.new("QA sunlight", sun_data)
scene.collection.objects.link(sun)
sun.rotation_euler = (.57, -.41, -.78)
cam = bpy.data.objects.new("QA camera", bpy.data.cameras.new("QA camera"))
scene.collection.objects.link(cam)
cam.data.clip_start = .02
scene.camera = cam
bpy.ops.mesh.primitive_plane_add(size=800, location=(0, 0, -.013))
ground = bpy.context.object
ground.name = "QA temporary neutral grade"
ground_mat = bpy.data.materials.new("QA grey grade")
ground_mat.diffuse_color = (.236, .272, .26, 1)
ground.data.materials.append(ground_mat)
cutaway_objs = [o for o in asset.objects if o != root]
floors = {n: next(c for c in bpy.data.collections if c.name.startswith(f"F{n} | ")) for n in (1, 2, 3)}
camera_views = {
    "west": ((-40, 24, 13), (-1, 0, 5), 46, None),
    "northeast": ((35, 43, 18), (0, 0, 5), 50, None),
    "south": ((36, -45, 24), (0, -1, 6), 49, None),
    "roof": ((2, -.1, 58), (0, 0, 0), 44, None),
    "east_exit": ((26, 8.65, 4.20), (19.55, 9.0, 2.00), 45, None),
    "waiting_171": ((9.23, -.53, 1.52), (9.88, 3.36, 1.46), 21, None),
    "classroom_277": ((17.84, 11.79, 5.88), (10.25, 8.55, 4.65), 19, None),
    "lounge": ((2.47, 1.64, 9.47), (5.49, 5.55, 9.02), 25, None),
    "lounge_south": ((7.26, 5.35, 9.49), (4.22, 1.42, 9.18), 23, None),
    "first_floor": ((1.5, 0.0, 54.5), (0, 0, 0), 44, 1),
    "second_floor": ((1.5, 0.0, 54.5), (0, 0, 0), 44, 2),
    "third_floor": ((1.5, 0.0, 54.5), (0, 0, 0), 44, 3),
}
indoor = {"waiting_171", "classroom_277", "lounge", "lounge_south"}
for view in views:
    pos, target, lens, cutaway = camera_views[view]
    cam.location = pos
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    if cutaway:
        cam.location = (0.0, 0.0, 54.5)
        cam.rotation_euler = (0.0, 0.0, 0.0)
    cam.data.type = "PERSP" if view in indoor or view == "east_exit" else "ORTHO"
    cam.data.lens = lens
    cam.data.ortho_scale = lens
    for o in cutaway_objs:
        o.hide_render = bool(cutaway)
    for n, coll in floors.items():
        for o in list(coll.all_objects):
            o.hide_render = bool(cutaway and (n != cutaway or "suspended acoustic ceiling" in o.name or "luminaires" in o.name))
    ground.hide_render = bool(cutaway) or view in indoor
    sun.hide_render = view in {"waiting_171", "lounge", "lounge_south"}
    scene.render.filepath = str(outdir / f"{view}.jpg")
    bpy.ops.render.render(write_still=True)
