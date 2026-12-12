"""Render the committed scopes from the opened Lawson modular asset."""
import hashlib
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

out=Path(__file__).resolve().parent/"renders"
out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
asset=Path(bpy.data.filepath)
digest=hashlib.sha256(asset.read_bytes()).hexdigest()
mode=sys.argv[-1] if "--" in sys.argv else "all"
subjects={
 "commons_floor": ((12.9,-4.0,2.62),(2.8,-13.5,4.60),20,False),
 "commons_stair": ((8.4,-13.6,2.60),(3.53,-19.26,3.90),19,False),
 "commons_gallery": ((-.18,-3.95,6.96),(6.2,-14.8,5.11),17,False),
 "ne_enclosed_stair": ((7.78,36.85,2.75),(12.7,37.15,3.46),19,False),
 "sw_enclosed_stair": ((-13.99,-28.30,7.13),(-13.95,-22.20,7.42),20,False),
 "data_center": ((.45,-8.75,7.11),(-3.85,-9.61,6.90),20,False),
 "lecture_1142": ((2.05,13.70,3.10),(8.0,1.65,2.09),17,False),
 "kurz_lobby": ((4.60,-37.03,2.59),(3.28,-29.2,2.82),18,False),
 "exterior_southeast": ((47,-77,26),(0,-8,6),42,True),
 "exterior_east_commons": ((49,-12,18),(2,-8,7),38,True),
 "exterior_northwest": ((-49,79,29),(0,9,7),43,True),
 "exterior_roof": ((-9,-16,137),(0,0,0),38,True),
}
scene.render.engine="CYCLES"
scene.cycles.samples=14
scene.cycles.use_denoising=True
scene.render.resolution_x=940
scene.render.resolution_y=600
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="JPEG"
scene.render.image_settings.quality=94
scene.view_settings.view_transform="AgX"
scene.view_settings.look="AgX - Medium High Contrast"
world=bpy.data.worlds.new("Lawson r05 render daylight")
world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(.75,.83,1,1)
world.node_tree.nodes["Background"].inputs[1].default_value=.67
scene.world=world
key=bpy.data.lights.new("Daylight","SUN")
key.energy=2.0
key.angle=.11
sun=bpy.data.objects.new("Daylight",key)
scene.collection.objects.link(sun)
sun.rotation_euler=(.55,-.65,-.38)
meta={}
camera=bpy.data.cameras.new("Lawson proof camera")
cam=bpy.data.objects.new("Lawson proof camera",camera)
scene.collection.objects.link(cam)
scene.camera=cam
for name,(eye,target,lens,exterior) in subjects.items():
    if (mode=="interior" and exterior) or (mode=="exterior" and not exterior):
        continue
    cam.location=eye
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
    camera.lens=lens
    scene.view_settings.exposure=.28 if exterior else 1.00
    scene.render.filepath=str(out / (name+".jpg"))
    bpy.ops.render.render(write_still=True)
    meta[name]={"eye":eye,"target":target,"lens_mm":lens}
(out / ("metadata_"+mode+".json")).write_text(json.dumps({"asset_sha256":digest,"version":bpy.app.version_string,"views":meta},indent=2)+"\n")
