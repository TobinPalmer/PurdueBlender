"""Render the Railway r03 interior photo poses and cuts without saving the asset."""
from pathlib import Path
import hashlib
import json
import math
import sys

import bmesh
import bpy
from mathutils import Vector

out=Path(sys.argv[sys.argv.index("--")+1]); out.mkdir(exist_ok=True,parents=True)
selected=sys.argv[sys.argv.index("--")+2].split(",") if len(sys.argv)>sys.argv.index("--")+2 else []
source=Path(bpy.data.filepath)
sc=bpy.context.scene
co=bpy.data.collections["Asset_american_railway_building"]
angle=math.radians(39.37)
ox=Vector((-.478138,-.657878,0))
ux=Vector((math.cos(angle),math.sin(angle),0))
uy=Vector((-math.sin(angle),math.cos(angle),0))
def point(x,y,z):
    return ox+ux*(x-15.855/2)+uy*(y-8.282/2)+Vector((0,0,z))
sc.render.engine="CYCLES"
sc.cycles.device="CPU"
sc.cycles.samples=16
sc.cycles.use_denoising=True
sc.cycles.transparent_max_bounces=18
sc.render.use_persistent_data=True
sc.view_settings.view_transform="AgX"
sc.render.image_settings.file_format="JPEG"
sc.render.image_settings.quality=94
sc.render.resolution_x=1000
sc.render.resolution_y=680
world=bpy.data.worlds.new("RAIL r03 review daylight")
world.use_nodes=True
bg=world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value=(.70,.80,.92,1)
bg.inputs["Strength"].default_value=.72
sc.world=world
sun_data=bpy.data.lights.new("RAIL r03 review sun","SUN")
sun_data.energy=2.1
sun_data.angle=.08
sun=bpy.data.objects.new(sun_data.name,sun_data)
sc.collection.objects.link(sun)
sun.rotation_euler=(.40,-.60,-.50)
cam=bpy.data.objects.new("RAIL camera",bpy.data.cameras.new("RAIL camera"))
sc.collection.objects.link(cam)
sc.camera=cam; cam.data.clip_start=.035

views={
 "S21a_graduate_studio":((14.2,6.8,4.43),(4.85,3.10,4.50),16,None),
 "S21b_graduate_studio":((13.80,1.46,4.43),(4.15,5.90,4.57),15,None),
 "S21c_from_teaming_room":((14.25,6.10,1.62),(3.50,4.0,1.59),17,None),
 "S21d_cafe_and_stair":((8.75,3.49,1.60),(2.54,6.0,1.46),16,None),
 "S22a_glass_pods":((9.12,4.69,1.57),(13.68,4.65,1.52),17,None),
 "S22b_northwest_aisle":((9.59,6.57,4.39),(3.49,5.9,4.31),17,None),
 "first_floor_cut":((7.9275,4.141,23.0),(7.9275,4.141,0),None,2.05),
 "second_floor_cut":((7.9275,4.141,23.0),(7.9275,4.141,0),None,4.85),
}
meta={"asset_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),"blender":bpy.app.version_string,
      "engine":"CYCLES","samples":16,"views":{}}
for name,(eye,target,lens,cut) in views.items():
    if selected and name not in selected:
        continue
    cam.location=point(*eye)
    cam.rotation_euler=(point(*target)-cam.location).to_track_quat("-Z","Y").to_euler()
    sc.view_settings.exposure=.46 if not cut else .0
    meshes={}
    if cut is None:
        cam.data.type="PERSP"; cam.data.lens=lens
        sc.render.resolution_x=1000; sc.render.resolution_y=680
    else:
        cam.data.type="ORTHO"; cam.data.ortho_scale=21.5
        cam.rotation_euler=(0,0,angle)
        sc.render.resolution_x=1150; sc.render.resolution_y=720
        for ob in co.objects:
            if ob.type!="MESH":
                continue
            previous=ob.data
            copy=previous.copy()
            mesh=bmesh.new(); mesh.from_mesh(copy)
            mt=ob.matrix_world.inverted()
            bmesh.ops.bisect_plane(mesh,geom=mesh.verts[:]+mesh.edges[:]+mesh.faces[:],
                                dist=.0001,plane_co=mt@Vector((0,0,cut)),
                                plane_no=ob.matrix_world.to_3x3().transposed()@Vector((0,0,1)),clear_outer=True)
            mesh.to_mesh(copy); mesh.free()
            ob.data=copy; meshes[ob]=(previous,copy)
        area=bpy.data.lights.new("RAIL plan fill","SUN")
        area.energy=1.85
        light=bpy.data.objects.new(area.name,area)
        sc.collection.objects.link(light)
    sc.render.filepath=str(out/(name+".jpg"))
    bpy.ops.render.render(write_still=True)
    if cut:
        bpy.data.objects.remove(light,do_unlink=True)
    for ob,(previous,copy) in meshes.items():
        ob.data=previous; bpy.data.meshes.remove(copy)
    meta["views"][name]={"eye_building_frame":eye,"target_building_frame":target,"lens_mm":lens,"cut_z":cut}
    (out/"render_meta.json").write_text(json.dumps(meta,indent=2)+"\n")
