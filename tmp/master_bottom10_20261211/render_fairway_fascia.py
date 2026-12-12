"""Render the exact evaluated retained and addition surfaces together."""
import json
from pathlib import Path

import bpy
from mathutils import Vector
import numpy as np

W=Path(__file__).parent
stem=W/"fairway-fascia-world_triangles"
index=json.loads(stem.with_name(stem.name+"_index.json").read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine="BLENDER_WORKBENCH"
scene.render.resolution_x=1100
scene.render.resolution_y=867
scene.display.shading.light="STUDIO"
scene.display.shading.color_type="OBJECT"
scene.display.shading.show_cavity=True
origin=np.array((-1122.,512.,0.))
objects={
    "FCH_Exterior_Masonry":(.47,.27,.16),
    "FCH_Exterior_Trim_Porches":(.77,.73,.60),
    "FCH_Roof_Dormers_RTUs":(.24,.25,.26),
    "FCH_Exterior_Glazing":(.13,.18,.22),
    "FCH_Site_Patios_Gazebo_Furn":(.63,.59,.47),
    "Fairway_Addition_Trial_Exterior_Shell":(.48,.235,.155),
    "Fairway_Addition_Trial_Hipped_Roof":(.19,.21,.24),
    "Fairway_Addition_Trial_Window_Bands":(.32,.33,.36),
}
with np.load(stem.with_suffix(".npz")) as arrays:
    for row in index["objects"]:
        name=row["name"]
        if row["building"]!="206" or name not in objects:
            continue
        t=arrays[row["id"]].reshape(-1,3)-origin
        verts,ids=np.unique(t,axis=0,return_inverse=True)
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(verts.tolist(),[],ids.reshape(-1,3).tolist())
        if name=="Fairway_Addition_Trial_Hipped_Roof":
            for polygon in mesh.polygons:
                polygon.use_smooth=True
            mesh.set_sharp_from_angle(angle=.36)
        obj=bpy.data.objects.new(name,mesh)
        obj.color=(*objects[name],1)
        scene.collection.objects.link(obj)
camera=bpy.data.cameras.new("Junction View")
camera.type="ORTHO"
camera.ortho_scale=65
o=bpy.data.objects.new("Junction View",camera)
scene.collection.objects.link(o)
scene.camera=o
for label,coords in (("southeast",(48,-55,31)),("northeast",(48,50,35)),("overhead",(3,2,68))):
    o.location=coords
    o.rotation_euler=(Vector((0,0,4))-o.location).to_track_quat("-Z","Y").to_euler()
    scene.render.filepath=str(W/f"fairway-fascia-{label}.png")
    bpy.ops.render.render(write_still=True)
