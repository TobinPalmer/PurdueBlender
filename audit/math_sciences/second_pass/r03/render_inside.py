"""Render independent crop and interior diagnostic views without saving edits."""
import hashlib
import json
import sys
from pathlib import Path
import bpy
from mathutils import Vector

asset = Path(bpy.data.filepath)
out = asset.parents[2] / "audit/math_sciences/second_pass/r03/inside"
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 5
s.cycles.use_denoising = True
s.world = bpy.data.worlds.new("Review sky")
s.world.use_nodes = True
s.world.node_tree.nodes["Background"].inputs[0].default_value = (.68, .74, .86, 1)
s.world.node_tree.nodes["Background"].inputs[1].default_value = .45
sun = bpy.data.lights.new("Review Sun", "SUN")
sun.energy = 2.5
o = bpy.data.objects.new(sun.name, sun); s.collection.objects.link(o); o.rotation_euler = (.6, -.65, -.7)
extra = bpy.data.lights.new("Review diagnostic fill", "AREA")
extra.energy = 260; extra.shape = "DISK"; extra.size = 4
fill = bpy.data.objects.new(extra.name, extra); s.collection.objects.link(fill); fill.hide_render=True
s.view_settings.view_transform = "AgX"
s.render.resolution_x, s.render.resolution_y = 720, 500
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "JPEG"
s.render.image_settings.quality = 90
cam = bpy.data.cameras.new("Review camera")
obj = bpy.data.objects.new(cam.name,cam); s.collection.objects.link(obj); s.camera=obj
views = {
    "lecture_rear":((6.24,18.72,3.77),(6.28,32.8,1.42),19,None),
    "lecture_stage":((5.8,32.8,1.64),(6.4,20.7,2.03),16,None),
    "office_hall":((5.92,10.45,34.88),(5.89,-13.5,34.79),21,None),
    "stair":((7.14,-27.28,13.29),(11.83,-27.3,13.56),19,None),
    "lifts":((2,-21.2,13.38),(2,-25.3,13.1),17,None),
}
selected = set(sys.argv[sys.argv.index("--")+1:]) if "--" in sys.argv else set()
meta = {"sha256":hashlib.sha256(asset.read_bytes()).hexdigest(),"blender":bpy.app.version_string,"views":{}}
if selected and (out/"render_meta.json").exists():
    prior = json.loads((out/"render_meta.json").read_text())
    if prior["sha256"] == meta["sha256"]:
        meta["views"] = prior["views"]
for name,(eye,target,lens,ortho) in views.items():
    if selected and name not in selected:
        continue
    if name.endswith("_diagnostic") or name == "north_lecture_wing":
        fill.location = Vector(eye)+Vector((0,0,.45))
        fill.rotation_euler = (Vector(target)-fill.location).to_track_quat("-Z","Y").to_euler()
        fill.hide_render = False
    else:
        fill.hide_render = True
    obj.location = eye
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
    cam.type = "ORTHO" if ortho else "PERSP"
    cam.lens = lens
    if ortho:
        cam.ortho_scale = ortho
    s.render.filepath = str(out/(name + ".jpg"))
    bpy.ops.render.render(write_still=True)
    meta["views"][name] = {"eye":eye,"target":target,"lens":lens,"ortho":ortho,"diagnostic_fill":name.endswith("_diagnostic") or name=="north_lecture_wing","cutaway":False}
    (out/"render_meta.json").write_text(json.dumps(meta,indent=2)+"\n")
