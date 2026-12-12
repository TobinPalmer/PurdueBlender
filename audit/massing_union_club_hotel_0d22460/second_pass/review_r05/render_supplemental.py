"""Render and check the frozen Union Club Hotel without modifying the saved asset."""
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

root=Path(__file__).resolve().parent
p=Path(bpy.data.filepath)
sha=hashlib.sha256(p.read_bytes()).hexdigest()
asset=bpy.data.collections["Asset_massing_union_club_hotel_0d22460"]
offset=Vector((235.802,-284.826,0))
scene=bpy.context.scene
scene.render.engine="CYCLES"
scene.cycles.samples=8
scene.cycles.use_denoising=True
scene.cycles.transparent_max_bounces=12
scene.cycles.transmission_bounces=10
scene.cycles.max_bounces=10
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="JPEG"
scene.render.image_settings.quality=93
scene.render.film_transparent=False
scene.render.threads_mode="FIXED"
scene.render.threads=6
scene.view_settings.view_transform="AgX"
scene.world=bpy.data.worlds.new("Review sky")
scene.world.use_nodes=True
nodes=scene.world.node_tree.nodes
bg=nodes.get("Background")
bg.inputs[0].default_value=(.64,.74,.91,1)
bg.inputs[1].default_value=.60
bpy.ops.mesh.primitive_plane_add(size=1000,location=tuple(offset+Vector((0,50,-.265))))
ground=bpy.context.object
ground.name="Review ground"
material=bpy.data.materials.new("Review ground neutral")
material.diffuse_color=(.24,.261,.257,1)
material.use_nodes=True
material.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.24,.261,.257,1)
ground.data.materials.append(material)
light=bpy.data.lights.new("Directional review sunlight","SUN")
light.energy=2.25
light.angle=.15
sun=bpy.data.objects.new(light.name,light)
scene.collection.objects.link(sun)
sun.rotation_euler=(math.radians(33),math.radians(-32),math.radians(-34))
camd=bpy.data.cameras.new("Review camera")
cam=bpy.data.objects.new(camd.name,camd)
scene.collection.objects.link(cam)
scene.camera=cam
folder=root/"supplemental"
folder.mkdir(exist_ok=True)


views = {
    "hidden_bar": ((8.45,20.62,1.65),(8.58,22.90,1.54),20,[(8.3,22.2,2.54)]),
    "bay_suite": ((28.75,42.3,1.61),(30.64,45.0,1.22),20,[(29.87,44.07,2.70),(27.75,43.13,2.62)]),
    "typical_guestroom": ((24.6,48.23,8.40),(29.41,50.65,7.85),20,[(26.68,49.72,9.20),(28.49,51.2,9.20)]),
}
settings = {"asset_sha256":sha,"blender":bpy.app.version_string,"views":{}}
for name,(eye,aim,lens,lighting) in views.items():
    lamps=[]
    for point in lighting:
        lamp=bpy.data.lights.new("Independent photo review fill","AREA")
        lamp.energy=137
        lamp.shape="DISK"
        lamp.size=.87
        light_object=bpy.data.objects.new(lamp.name,lamp)
        scene.collection.objects.link(light_object)
        light_object.location=Vector(point)+offset
        lamps.append(light_object)
    cam.location = Vector(eye) + offset
    cam.rotation_euler = (Vector(aim)-Vector(eye)).to_track_quat("-Z","Y").to_euler()
    camd.type, camd.lens = "PERSP", lens
    width,height=850,620
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.filepath = str(folder/(name+".jpg"))
    bpy.ops.render.render(write_still=True)
    for light_object in lamps:
        bpy.data.objects.remove(light_object,do_unlink=True)
    settings["views"][name] = {"location_local":eye,"aim_local":aim,"focal_length_mm":lens,
        "resolution":[width,height],"review_light_positions_local":lighting}
(folder/"render_settings.json").write_text(json.dumps(settings,indent=2)+"\n",encoding="utf-8")
