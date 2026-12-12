"""Fresh-open structural inspection and reproducible review views for Matthews Hall."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector
import bmesh

outdir = Path(sys.argv[sys.argv.index("--") + 1])
views = sys.argv[sys.argv.index("--") + 2:]
outdir.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
asset = bpy.data.collections["Asset_massing_matthews_hall_mthw_9326885"]
root = bpy.data.objects["AssetRoot"]
meshes = [o for o in asset.all_objects if o.type == "MESH"]
asset_bounds = [o.matrix_world @ Vector(v) for o in meshes for v in o.bound_box]
sha = hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
report = {
    "sha256": sha,
    "scene_name": scene.name,
    "collection_name": asset.name,
    "collection_reachable": asset in scene.collection.children_recursive,
    "collections": {col.name: len(col.all_objects) for col in asset.children},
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
shells = [bpy.data.objects[name] for name in (
    "Matthews Hall (MTHW)", "MTHW_NorthWing_Walls", "MTHW_NEProjection_Walls")]
report["masonry_shell_topology"] = {}
for shell in shells:
    bm = bmesh.new()
    bm.from_mesh(shell.data)
    report["masonry_shell_topology"][shell.name] = {
        "faces": len(bm.faces), "nonmanifold_edges": sum(not edge.is_manifold for edge in bm.edges)}
    bm.free()
main_shell = shells[0]
for name, pos, direction in (
        ("east_daylight_opening", (-210,-321.35,2.15), (-1,0,0)),
        ("east_masonry_pier", (-210,-320.13,2.15), (-1,0,0)),
        ("centre_open_to_attic_in_outer_shell", (-227.5,-304.7,1.99), (0,0,1))):
    hit, location, normal, index = main_shell.ray_cast(Vector(pos), Vector(direction))
    report.setdefault("hollow_shell_ray_hits_m", {})[name] = round((location-Vector(pos)).length,4) if hit else None
seats = next(obj for obj in meshes if obj.name.startswith("MTHW 210 seating, rows") and obj.name.endswith("| seat"))
neighbors = [[] for _ in seats.data.vertices]
for edge in seats.data.edges:
    first, second = edge.vertices
    neighbors[first].append(second)
    neighbors[second].append(first)
visited = set()
seat_pans = Counter()
seat_backs = Counter()
for start in range(len(neighbors)):
    if start in visited:
        continue
    component = [start]
    visited.add(start)
    for vertex in component:
        for other in neighbors[vertex]:
            if other not in visited:
                visited.add(other)
                component.append(other)
    points = [seats.matrix_world @ seats.data.vertices[i].co for i in component]
    lo, hi = min(point.z for point in points), max(point.z for point in points)
    height = round(hi-lo, 3)
    if height == .07:
        seat_pans[round(lo, 2)] += 1
    elif height == .45:
        seat_backs[round(lo, 2)] += 1
report["auditorium_seat_pans_by_elevation_m"] = dict(sorted(seat_pans.items()))
report["auditorium_seat_backs_by_elevation_m"] = dict(sorted(seat_backs.items()))
report["auditorium_fixed_seats_verified"] = sum(seat_pans.values())
assert sum(seat_pans.values()) == sum(seat_backs.values()) == 220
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
scene.cycles.samples = 8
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

world = bpy.data.worlds.new("Matthews QA daylight")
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
# The asset preserves campus coordinates. Camera coordinates below are relative to this
# southwest-corner reference and are independent of the Blender object's origin.
origin = Vector((-239.0447, -331.6559, 0))
east, north = Vector((.99993,.01169,0)), Vector((-.00541,.99999,0))

def campus(pos):
    return origin + east*pos[0] + north*pos[1] + Vector((0,0,pos[2]))
cutaway_objs = [o for o in asset.objects if o != root]
floors = {n: bpy.data.collections[f"Matthews F{n}"] for n in (1, 2, 3)}
stack = bpy.data.collections["Matthews stair cores"]
attic = [o for o in asset.all_objects if o.name.startswith("Unoccupied attic")]
covers = [o for o in asset.all_objects if o.name.startswith("MTHW 210 auditorium floor") and o.name.endswith("| iact")]
camera_views = {
    "south_frontal": ((11.86,-27,2.35),(11.85,0,6.20),32,None),
    "south_east": ((63, -64, 40), (11.4, 27.1, 8.5), 87, None),
    "southwest": ((-59,-57,35),(11.4,24.1,8.0),81,None),
    "northeast": ((58,119,37),(11.4,36.1,8.0),85,None),
    "roof": ((12,38,114),(12,37,0),90,None),
    "south_portico": ((13,-12,3.55),(11.85,-.1,3.9),42,None),
    "east_portal": ((34,24.25,4.46),(23,25.1,6.4),28,None),
    "auditorium": ((9.4,61.1,8.16),(13.76,71.5,6.8),19,None),
    "auditorium_reverse": ((10.15,72.2,7.68),(12.2,62.2,6.7),23,None),
    "stair": ((15.98,25.46,7.27),(21.85,25.32,8.18),21,None),
    "vestibule": ((11.78,.74,1.62),(11.80,5.62,1.87),24,None),
    "portrait": ((9.72,5.80,2.48),(7.85,5.80,2.25),34,None),
    "selling": ((14.54,2.91,11.77),(18.53,8.05,11.64),28,None),
    "computer_301": ((7.55,1.35,11.87),(5.10,9.06,10.50),22,None),
    "floor_2": ((14.2,37.9,91.0),(14.1,37.0,0),87,2),
    "floor_3": ((14.2,26.9,85.0),(14.1,26.0,0),75,3),
}
indoor = {"auditorium","auditorium_reverse","stair","vestibule","selling","computer_301","portrait"}
for view in views:
    pos, target, lens, cutaway = camera_views[view]
    cam.location = campus(pos)
    cam.rotation_euler = (campus(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    if cutaway:
        cam.rotation_euler = (0.0, 0.0, math.pi)
        scene.render.resolution_x, scene.render.resolution_y = 500, 780
    else:
        scene.render.resolution_x, scene.render.resolution_y = 780, 520
    cam.data.type = "PERSP" if view in indoor or view in {"east_portal", "south_portico", "south_frontal"} else "ORTHO"
    cam.data.lens = lens
    cam.data.ortho_scale = lens
    for o in cutaway_objs + attic + list(stack.all_objects):
        o.hide_render = bool(cutaway)
    for n, coll in floors.items():
        for o in list(coll.all_objects):
            o.hide_render = bool(cutaway and (n != cutaway or "suspended ceiling" in o.name or "troffer" in o.name or o in covers))
    ground.hide_render = bool(cutaway) or view in indoor
    sun.hide_render = False
    scene.render.filepath = str(outdir / f"{view}.jpg")
    bpy.ops.render.render(write_still=True)
