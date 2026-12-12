"""Consistent second-pass review renders for one building library.

blender -b <asset.blend> --python render_views.py -- <collection> <out_dir> [res=1600] [views=all|n,s,e,w,ne,nw,se,sw,top,...]
Extra views can be given as name:az_deg:elev_deg:dist_scale[:target_z_frac][:focal_mm], e.g. ent_s:180:8:0.45:0.2:50

Neutral daylight (sun + uniform sky), EEVEE, perspective cameras aimed at the collection's bounds centre.
Azimuth is the compass direction the CAMERA sits at (0 = north of the building looking south, 90 = east ...).
Writes <out_dir>/<view>.png plus render_meta.json (asset sha256, bounds, camera settings).
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
coll_name, out_dir = argv[0], Path(argv[1])
opts = dict(a.split("=", 1) for a in argv[2:] if "=" in a and ":" not in a)
extra = [a for a in argv[2:] if ":" in a]
res = int(opts.get("res", 1600))
out_dir.mkdir(parents=True, exist_ok=True)

STD = {
    "n": (0, 12, 1.0), "e": (90, 12, 1.0), "s": (180, 12, 1.0), "w": (270, 12, 1.0),
    "ne": (45, 22, 1.05), "se": (135, 22, 1.05), "sw": (225, 22, 1.05), "nw": (315, 22, 1.05),
    "top": (180, 89.0, 1.25),
}
want = opts.get("views", "all")
views = {k: (*v, 0.45, 35) for k, v in STD.items() if want == "all" or k in want.split(",")}
for e in extra:
    p = e.split(":")
    views[p[0]] = (float(p[1]), float(p[2]), float(p[3]), float(p[4]) if len(p) > 4 else 0.45, float(p[5]) if len(p) > 5 else 35)
    if len(p) > 6:  # explicit local target "x;y;z" -> stored as a 6th element
        views[p[0]] = (*views[p[0]], Vector(tuple(float(v) for v in p[6].split(";"))))

src = bpy.data.filepath
sha = hashlib.sha256(Path(src).read_bytes()).hexdigest()
coll = bpy.data.collections[coll_name]

# Fresh render scene that only instances the asset collection.
scene = bpy.data.scenes.new("SecondPassReview")
bpy.context.window.scene = scene if bpy.context.window else None
inst = bpy.data.objects.new("ReviewInstance", None)
inst.instance_type = "COLLECTION"
inst.instance_collection = coll
scene.collection.objects.link(inst)

pts = []
for ob in coll.all_objects:
    if ob.type in {"MESH", "CURVE", "SURFACE", "FONT"} and not ob.hide_render:
        pts += [ob.matrix_world @ Vector(c) for c in ob.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
size = hi - lo
ground_z = max(lo.z, 0.0) if lo.z < 0 else lo.z
radius = max(size.x, size.y) * 0.5

world = bpy.data.worlds.new("NeutralSky")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.78, 0.84, 0.92, 1)
bg.inputs[1].default_value = 0.9
scene.world = world
sun_data = bpy.data.lights.new("Sun", "SUN")
sun_data.energy = 3.2
sun_data.angle = math.radians(2.0)
sun = bpy.data.objects.new("Sun", sun_data)
sun.rotation_euler = (math.radians(50), 0, math.radians(35))
scene.collection.objects.link(sun)

ground = bpy.data.meshes.new("Ground")
g = radius * 6
ground.from_pydata([(-g, -g, 0), (g, -g, 0), (g, g, 0), (-g, g, 0)], [], [(0, 1, 2, 3)])
gob = bpy.data.objects.new("Ground", ground)
gob.location = ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, -0.02)
gm = bpy.data.materials.new("GroundGrey")
gm.use_nodes = True
next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.32, 0.33, 0.30, 1)
ground.materials.append(gm)
scene.collection.objects.link(gob)

for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        scene.render.engine = eng
        break
    except TypeError:
        continue
scene.render.engine = "CYCLES"
scene.cycles.samples = 5
scene.cycles.use_denoising = True
scene.render.resolution_percentage = 100
scene.render.resolution_x = res
scene.render.resolution_y = int(res * 0.625)
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 90
scene.view_settings.view_transform = "Standard"
try:
    scene.eevee.taa_render_samples = 32
except AttributeError:
    pass

cam_data = bpy.data.cameras.new("ReviewCam")
cam = bpy.data.objects.new("ReviewCam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
centre = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, 0))

meta = {"asset": src, "asset_sha256": sha, "collection": coll_name, "bounds_min": list(lo), "bounds_max": list(hi),
        "engine": scene.render.engine, "resolution": [scene.render.resolution_x, scene.render.resolution_y],
        "lighting": "sun 3.2 W/m2 at 50deg elev/azimuth 35deg + uniform sky (0.78,0.84,0.92) x0.9, Standard view transform",
        "views": {}}
for name, spec in views.items():
    az, el, dscale, tz, focal = spec[:5]
    cam_data.lens = focal
    target = spec[5] if len(spec) > 5 else centre + Vector((0, 0, ground_z + size.z * tz))
    dist = (radius * 1.55 + size.z * 0.9) * dscale * (35 / focal)
    if el >= 88:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = max(size.x, size.y) * 1.15 * dscale / 1.25
        cam.location = target + Vector((0, 0, size.z + 50))
        cam.rotation_euler = (0, 0, 0)
    else:
        cam_data.type = "PERSP"
        a, e = math.radians(az), math.radians(el)
        cam.location = target + Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * dist
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_data.clip_end = dist * 10 + 500
    scene.render.filepath = str(out_dir / f"{name}.jpg")
    bpy.ops.render.render(write_still=True, scene=scene.name)
    meta["views"][name] = {"azimuth_deg": az, "elevation_deg": el, "focal_mm": focal, "type": cam_data.type,
                           "location": list(cam.location), "target": list(target)}
(out_dir / "render_meta.json").write_text(json.dumps(meta, indent=2))
print("RENDERED", len(views), "views ->", out_dir, "sha", sha)
