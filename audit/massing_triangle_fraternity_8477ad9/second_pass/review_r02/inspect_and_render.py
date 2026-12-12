"""Independently inspect or render the frozen Triangle chapter-house asset."""

import ast
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ASSET_ID = "massing_triangle_fraternity_8477ad9"
arguments = sys.argv[sys.argv.index("--") + 1:]
expected, *views = arguments
path = Path(bpy.data.filepath)
with path.open("rb") as file:
    digest = hashlib.file_digest(file, "sha256").hexdigest()
assert digest == expected, (digest, expected)
scene = bpy.context.scene
collection = bpy.data.collections[f"Asset_{ASSET_ID}"]
root = collection.all_objects.get("AssetRoot")
assert root is not None
meshes = [obj for obj in collection.all_objects if obj.type == "MESH"]
all_bounds = [obj.matrix_world @ Vector(v) for obj in meshes for v in obj.bound_box]
result = {
    "sha256": digest,
    "blender_version": bpy.app.version_string,
    "scene": scene.name,
    "collection": collection.name,
    "collection_reachable": collection in scene.collection.children_recursive,
    "root_transform_is_identity": root.matrix_world.is_identity,
    "bounds_min": [round(min(v[axis] for v in all_bounds), 4) for axis in range(3)],
    "bounds_max": [round(max(v[axis] for v in all_bounds), 4) for axis in range(3)],
    "object_types": dict(Counter(obj.type for obj in collection.all_objects)),
    "external_libraries": [lib.filepath for lib in bpy.data.libraries],
    "unpacked_image_paths": [image.filepath for image in bpy.data.images
                             if image.source == "FILE" and image.filepath and not image.packed_file],
    "orphaned_members": [obj.name for obj in collection.all_objects if obj != root and obj.parent != root],
    "hidden_members": [obj.name for obj in collection.all_objects if obj.hide_render or obj.hide_viewport],
    "nonfinite_meshes": [obj.name for obj in meshes if any(
        not math.isfinite(value) for vertex in obj.data.vertices for value in vertex.co)],
    "shell_topology": {},
}
for mesh in meshes:
    if not mesh.name.endswith("_Walls"):
        continue
    model = bmesh.new()
    model.from_mesh(mesh.data)
    result["shell_topology"][mesh.name] = {
        "faces": len(model.faces), "nonmanifold_edges": sum(not edge.is_manifold for edge in model.edges),
    }
    model.free()
tree = ast.parse((HERE.parent / "base.py").read_text(encoding="utf-8"))
geo = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
           and any(isinstance(t, ast.Name) and t.id == "GIS_RING_LON_LAT" for t in n.targets))
campus = [Vector(((lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274)),
                  (lat - 40.4274) * 111040, 0)) for lon, lat in geo]
origin = campus[19]
east = (campus[9] - campus[8]).normalized()
north = Vector((-east.y, east.x, 0))


plan = [((point-origin).dot(east), (point-origin).dot(north)) for point in campus]
envelopes = [
    [plan[j] for j in (19,18,17,16,15,14,13,12)] + [(14.48,14.96),(14.48,16.209),(5.79,16.209),(5.79,14.94),plan[4]],
    [(5.79,16.210),plan[10],plan[9],plan[8]],
    [(14.48,14.96),plan[12],plan[11],(14.48,16.208)],
    [plan[5],(5.79,14.938),plan[7],plan[6]],
]


def inside(x, y, polygon):
    crossed = False
    for (ax, ay), (bx, by) in zip(polygon, polygon[1:] + polygon[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            crossed = not crossed
    return crossed


def edge_distance(x, y, polygon):
    gaps = []
    for (ax, ay), (bx, by) in zip(polygon, polygon[1:] + polygon[:1]):
        dx, dy = bx - ax, by - ay
        t = min(1, max(0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        gaps.append(math.hypot(x - ax - t * dx, y - ay - t * dy))
    return min(gaps)


inside_meshes = bpy.data.collections["Interior_Triangle"].all_objects
outliers = {}
for obj in inside_meshes:
    if obj.type != "MESH":
        continue
    hits = []
    for vertex in obj.data.vertices:
        point = obj.matrix_world @ vertex.co - origin
        x, y = point.dot(east), point.dot(north)
        if any(inside(x,y,outline) for outline in envelopes):
            continue
        distance = min(edge_distance(x,y,outline) for outline in envelopes)
        if distance > .075:
            hits.append((distance, x, y, point.z))
    if hits:
        outliers[obj.name] = {"vertices": len(hits), "furthest_m_and_local_position": [round(v, 3) for v in max(hits)]}
result["interior_footprint_outliers_75mm"] = outliers
(HERE / "fresh_open.json").write_text(json.dumps(result, indent=2) + "\n")
if not views:
    sys.exit(0)


def position(coords):
    x, y, z = coords
    return origin + x * east + y * north + Vector((0, 0, z))


def point_camera(obj, target):
    obj.rotation_euler = (target - obj.location).to_track_quat("-Z", "Y").to_euler()


angles = {
    "east": ((56, 9.5, 2.6), (20, 14.9, 3.9), 32),
    "southeast": ((48, -24, 3.2), (18.0, 12.0, 3.9), 29),
    "northwest": ((-20, 41, 8.1), (12.5, 18.6, 3.4), 27),
    "lounge_fireplace": ((13.5, 6.1, 2.65), (2.35, 7.2, 2.70), 22),
    "lounge_windows": ((7.0, 7.5, 2.67), (15.5, 9.0, 2.7), 22),
}
scene.render.engine = "CYCLES"
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.render.image_settings.file_format = "PNG"
scene.render.resolution_x = 900
scene.render.resolution_y = 620
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "AgX"

world = bpy.data.worlds.new("Triangle review daylight")
world.use_nodes = True
background = world.node_tree.nodes.get("Background")
background.inputs[0].default_value = (.53, .64, .83, 1.0)
background.inputs[1].default_value = .48
scene.world = world
sun_data = bpy.data.lights.new("Triangle review sun", type="SUN")
sun_data.energy = 2.1
sun = bpy.data.objects.new(sun_data.name, sun_data)
scene.collection.objects.link(sun)
sun.location = position((60, -40, 67))
point_camera(sun, position((0, 0, 0)))
bpy.ops.mesh.primitive_plane_add(size=500, location=position((0, 0, -.01)))
ground = bpy.context.object
ground_mat = bpy.data.materials.new("Triangle review context")
ground_mat.diffuse_color = (.36, .35, .32, 1)
ground.data.materials.append(ground_mat)
bpy.ops.object.camera_add()
cam = bpy.context.object
cam.data.clip_start = .025
scene.camera = cam
for name in views:
    loc, target, lens = angles[name]
    cam.location = position(loc)
    point_camera(cam, position(target))
    cam.data.lens = lens
    ground.hide_render = name.startswith("lounge")
    scene.render.filepath = str(HERE / f"{name}.png")
    bpy.ops.render.render(write_still=True)
