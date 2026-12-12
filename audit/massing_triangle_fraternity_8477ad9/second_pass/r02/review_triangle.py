"""Fresh-open structural inspection and reproducible review views for Triangle House."""
from collections import Counter
import hashlib
import json
import math
import bmesh
from pathlib import Path
import sys

import bpy
from mathutils import Vector

outdir = Path(sys.argv[sys.argv.index("--") + 1])
views = sys.argv[sys.argv.index("--") + 2:]
outdir.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
asset = bpy.data.collections["Asset_massing_triangle_fraternity_8477ad9"]
root = bpy.data.objects["AssetRoot"]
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
walls={}
for name in ("SouthWest","North","EntryHyphen","WorkshopGarage"):
    obj=bpy.data.objects[f"Triangle_{name}_Walls"]
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    walls[name]=sum(not e.is_manifold for e in bm.edges)
    bm.free()
report["non_manifold_edges_in_four_shells"]=walls
i_geom={}
east_limit=-264.678
for obj in bpy.data.collections["Interior_Triangle"].all_objects:
    if obj.type=="MESH":
        xs=[(obj.matrix_world@v.co).x for v in obj.data.vertices]
        if max(xs)>east_limit+.08:
            i_geom[obj.name]=round(max(xs)-east_limit,3)
report["interior_east_envelope_outliers_m"]=i_geom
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
scene.cycles.samples = 14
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

world = bpy.data.worlds.new("Triangle QA daylight")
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
bpy.ops.mesh.primitive_plane_add(size=800, location=(-283,-220,-.012))
ground = bpy.context.object
ground.name = "QA temporary neutral grade"
ground_mat = bpy.data.materials.new("QA grey grade")
ground_mat.diffuse_color = (.236, .272, .26, 1)
ground.data.materials.append(ground_mat)
origin=Vector((-300.005787,-232.465361,0))
x=Vector((.99964265,-.02673146,0)); y=Vector((.02673146,.99964265,0))
def campus(a):
    return origin+a[0]*x+a[1]*y+Vector((0,0,a[2]))
cutaway_objs=[o for o in asset.objects if o!=root]
floors={n:next(c for c in bpy.data.collections if c.name.startswith(f"F{n} ")) for n in (1,2,3)}
garage=bpy.data.collections["Garage workshop"]
views_def={
    "courtyard":((57,-20,22),(17,13,5),56,None),
    "east":((55,13.6,3.73),(19.8,15.0,4.6),35,None),
    "west":((-33,18,15),(15,14,4.5),50,None),
    "north":((5,67,20),(16.5,14.5,4.8),49,None),
    "roof":((16,13,54),(16,13,0),43,None),
    "lounge":((17.45,7.32,2.8),(3.83,3.95,2.74),23,None),
    "lounge_courtyard":((3.51,6.32,2.85),(16.3,9.2,2.71),23,None),
    "foyer":((16.32,13.27,2.77),(15.94,16.80,2.73),24,None),
    "dining":((2.0,10.12,2.66),(8.84,13.92,2.62),24,None),
    "floor_1":((16,14.21,49),(16,14.10,0),44,1),
    "floor_2":((16,14.21,49),(16,14.10,0),44,2),
    "floor_3":((17.7,20.21,49),(17.7,20.10,0),35,3),
}
inside={"lounge","lounge_courtyard","foyer","dining"}
for name in views:
    a,b,lens,cut=views_def[name]
    cam.location=campus(a)
    cam.rotation_euler=(campus(b)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.type="PERSP" if name in inside|{"east"} else "ORTHO"
    cam.data.lens=lens
    cam.data.ortho_scale=lens
    for o in cutaway_objs + list(garage.all_objects):
        o.hide_render=bool(cut)
    for n, coll in floors.items():
        for o in list(coll.all_objects):
            o.hide_render=bool(cut and (n!=cut or o.name.endswith("| ceilblack")))
    ground.hide_render=bool(cut) or name in inside
    sun.hide_render=False
    scene.render.filepath=str(outdir/(name+".jpg"))
    bpy.ops.render.render(write_still=True)
