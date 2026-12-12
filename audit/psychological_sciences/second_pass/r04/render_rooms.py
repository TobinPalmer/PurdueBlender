"""Render independent crop and interior diagnostic views without saving edits."""
import hashlib
import json
import sys
from pathlib import Path
import bpy
from mathutils import Vector

asset = Path(bpy.data.filepath)
out = asset.parents[2] / "audit/psychological_sciences/second_pass/r04/inside"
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
    "cross_corridor": ((-7.53,17.84,5.73),(11.8,17.84,5.49),23,None),
    "aed_corner": ((-8.32,14.43,5.73),(-6.52,16.48,5.49),19,None),
    "stem": ((-7.84,-4.40,5.75),(-7.75,-20,5.65),20,None),
    "north_screen": ((-8.3,22.96,1.7),(-7.8,19.5,1.44),18,None),
    "west_upper": ((-55,41,2.5),(-11.2,17,9.5),41,None),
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
    if name == "interior_f2_plan":
        sun.energy = 2.0
        o.rotation_euler=(.2,.25,0)
        for ob in list(bpy.data.collections["Asset_psychological_sciences"].all_objects):
            ob.hide_render = not ob.name.endswith("_S1")
    if name == "interior_f2_diagnostic":
        fill.location = Vector(eye)+Vector((.15,0,.7))
        fill.rotation_euler = (Vector(target)-fill.location).to_track_quat("-Z","Y").to_euler()
        fill.hide_render = False
    if name == "interior_stack":
        fill.hide_render = True
        for o in list(bpy.data.collections["Asset_psychological_sciences"].all_objects):
            o.hide_render = not (o.type == "MESH" and any(tag in o.name for tag in ("Interior", "Corridor", "Observation", "Glass", "Research_Desk", "Waiting_Seat")))
    obj.location = eye
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
    if name == "interior_f2_plan":
        obj.rotation_euler = (0,0,0)
    cam.type = "ORTHO" if ortho else "PERSP"
    cam.lens = lens
    if ortho:
        cam.ortho_scale = ortho
    s.render.filepath = str(out/(name + ".jpg"))
    bpy.ops.render.render(write_still=True)
    meta["views"][name] = {"eye":eye,"target":target,"lens":lens,"ortho":ortho,"diagnostic_fill":name=="interior_f2_diagnostic","cutaway":name in ("interior_stack", "interior_f2_plan")}
    (out/"render_meta.json").write_text(json.dumps(meta,indent=2)+"\n")
