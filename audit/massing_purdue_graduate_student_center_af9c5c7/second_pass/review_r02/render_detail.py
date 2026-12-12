"""Render the same frozen PGSC review file with source-matched and diagnostic cameras."""
import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Vector

out=Path(__file__).resolve().parent/"detail"
out.mkdir(exist_ok=True)
source=Path(bpy.data.filepath)
sha=hashlib.sha256(source.read_bytes()).hexdigest()
assert sha=="1a600677440b18174a498e7fe7dc8e0cb49789cffd761aba67d3e6a4ce33f25a"
scene=bpy.context.scene
scene.render.engine="CYCLES"
scene.cycles.samples=6
scene.cycles.use_denoising=True
scene.render.image_settings.file_format="JPEG"
scene.render.image_settings.quality=94
scene.render.resolution_percentage=100
scene.view_settings.view_transform="AgX"
scene.world=bpy.data.worlds.new("Independent PGSC lighting")
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get("Background")
bg.inputs[0].default_value=(.69,.76,.88,1)
bg.inputs[1].default_value=.55
sun=bpy.data.lights.new("Independent daylight","SUN")
sun.energy=2.5
sun.angle=.15
light=bpy.data.objects.new(sun.name,sun)
scene.collection.objects.link(light)
light.rotation_euler=(.51,-.51,-.61)
bpy.ops.mesh.primitive_plane_add(size=100, location=(0,0,-.011))
ground=bpy.context.object
material=bpy.data.materials.new("Independent neutral sidewalk")
material.diffuse_color=(.32,.31,.28,1)
ground.data.materials.append(material)

camera_data=bpy.data.cameras.new("Independent camera")
camera=bpy.data.objects.new(camera_data.name,camera_data)
scene.collection.objects.link(camera)
scene.camera=camera
axis_u=Vector((.6455,-.7638)).normalized()
axis_v=Vector((.7638,.6455)).normalized()
def uv(u,v,z):
    p=axis_u*u+axis_v*v
    return (p.x,p.y,z)
views={
 "front_ref02":((-18.88,-2.73,2.00),(0.70,-6.25,4.06),21.1,940,552),
 "front_eyelevel":(uv(-5.74,-24.2,1.64),uv(-2.40,-11.9,2.08),27,940,610),
 "reception_desk":(uv(-5.90,-11.27,1.65),uv(-5.23,-8.64,1.35),20,800,560),
 "interior_cutaway":((-20,-12.1,47.5),(-.85,-.30,0),32,870,680),
}
meta={"asset_sha256":sha,"blender":bpy.app.version_string,"views":{}}
for name,(eye,target,lens,w,h) in views.items():
    if name=="interior_cutaway":
        for o in bpy.data.collections["Asset_massing_purdue_graduate_student_center_af9c5c7"].all_objects:
            if o.type!="MESH":
                continue
            role=o.get("pgsc_role","")
            name_lower=o.name.lower()
            if any(k in name_lower for k in ("roof","coping","soffit","acoustic","ceiling grid")):
                o.hide_render=True
    camera.location=eye
    camera.rotation_euler=(Vector(target)-camera.location).to_track_quat("-Z","Y").to_euler()
    camera_data.lens=lens
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.filepath=str(out/(name+".jpg"))
    bpy.ops.render.render(write_still=True)
    meta["views"][name]={"eye":eye,"target":target,"lens_mm":lens,"resolution":[w,h],"cutaway":name=="interior_cutaway"}
    (out/"render_settings.json").write_text(json.dumps(meta,indent=2)+"\n",encoding="utf-8")
