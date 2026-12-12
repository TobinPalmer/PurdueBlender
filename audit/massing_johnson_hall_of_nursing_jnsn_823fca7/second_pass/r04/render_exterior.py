"""Render independent crop and interior diagnostic views without saving edits."""
import hashlib
import json
import sys
from pathlib import Path
import bpy
from mathutils import Vector

asset = Path(bpy.data.filepath)
out=Path(__file__).resolve().parent / "exterior"
out.mkdir(exist_ok=True)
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
def xyz(u,v,z):
    return (-176.384+.632104*u+.774883*v,226.407-.774883*u+.632104*v,z)
views={
 "southwest_street":(xyz(39,-29,3.3),xyz(17,7,4.25),42,None),
 "northwest_portal":(xyz(-16,-19,2.65),xyz(1,9,3.45),33,None),
 "northeast":(xyz(-5,51,11.8),xyz(17,15,4.15),43,None),
 "roof":(xyz(18,14,59),xyz(18,14,2.6),32,54)
}
bpy.ops.mesh.primitive_plane_add(size=180,location=xyz(17,13,-.017))
site=bpy.context.object
ground=bpy.data.materials.new("Review neutral paving")
ground.diffuse_color=(.17,.17,.16,1)
site.data.materials.append(ground)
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
