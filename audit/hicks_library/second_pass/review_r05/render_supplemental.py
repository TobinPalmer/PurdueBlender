"""Supplemental Hick's review angles from the frozen modular asset."""
import hashlib
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

root=Path(__file__).resolve().parent
digest=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert digest==sys.argv[-1]
scene=bpy.context.scene
camera=bpy.data.objects.new("Independent Hicks camera",bpy.data.cameras.new("Independent Hicks camera"))
scene.collection.objects.link(camera)
scene.camera=camera
scene.render.engine="CYCLES"
scene.cycles.samples=10
scene.cycles.use_denoising=True
scene.render.resolution_x=920
scene.render.resolution_y=575
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="JPEG"
scene.render.image_settings.quality=93
scene.view_settings.view_transform="AgX"
scene.view_settings.exposure=.38
settings={
  "ground_legacy_commons": ((7.1,-6.1,-3.64),(-7.4,1.5,-3.58),17, [(4,-4,-2.44),(-3,-6,-2.43),(-6,2,-2.4)]),
  "partial_basement": ((7.1,-6.45,-7.74),(-8.5,1.95,-7.84),17,[(4,-4,-6.26),(-5,3,-6.26),(-7,-4,-6.26)]),
  "stair_shell_detail": ((2.42,2.70,-3.97),(7.23,3.72,-1.57),18,[(4,3,-2.38),(6,3,2.82)]),
}
for name,(eye,aim,lens,lights) in settings.items():
    temporary=[]
    for i,loc in enumerate(lights):
        lamp=bpy.data.lights.new(f"Review illumination {i}","AREA")
        lamp.energy=165
        lamp.shape="DISK"
        lamp.size=3.25
        ob=bpy.data.objects.new(lamp.name,lamp)
        scene.collection.objects.link(ob)
        ob.location=loc
        temporary.append(ob)
    camera.location=eye
    camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.lens=lens
    scene.render.filepath=str(root/"supplemental"/f"{name}.jpg")
    bpy.ops.render.render(write_still=True)
    for ob in temporary:
        bpy.data.objects.remove(ob,do_unlink=True)
(root/"supplemental"/"render_settings.json").write_text(json.dumps({"asset_sha256":digest,"views":settings},indent=2)+"\n")
