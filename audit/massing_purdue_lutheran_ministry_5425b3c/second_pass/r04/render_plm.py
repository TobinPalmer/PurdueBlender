"""Fresh-open and render the saved Purdue Lutheran Ministry r02 Blender file."""
import hashlib
import json
from pathlib import Path
import sys
import bpy
from mathutils import Vector

asset = Path(bpy.data.filepath)
out = Path(__file__).resolve().parent
scene = bpy.context.scene
collection = bpy.data.collections["Asset_"+asset.stem]
objects = list(collection.all_objects)
root = bpy.data.objects["AssetRoot_"+asset.stem]
corners = [obj.matrix_world @ Vector(corner)
           for obj in objects if obj.type == "MESH" for corner in obj.bound_box]
bounds = [[fn(point[i] for point in corners) for i in range(3)] for fn in (min,max)]
hash_ = hashlib.sha256(asset.read_bytes()).hexdigest()
report = {
    "sha256":hash_,
    "blender":bpy.app.version_string,
    "objects":len(objects),
    "bounds":bounds,
    "root_location":list(root.location),
    "root_rotation":list(root.rotation_euler),
    "root_scale":list(root.scale),
    "linked_libraries":[lib.filepath for lib in bpy.data.libraries],
    "external_images":[img.filepath for img in bpy.data.images if img.source == "FILE" and not img.packed_file],
    "unmaterialled_meshes":[obj.name for obj in objects if obj.type == "MESH" and not obj.data.materials],
}
assert report["root_location"]==[0]*3 and report["root_rotation"]==[0]*3 and report["root_scale"]==[1]*3
assert bounds[0][2]>=-.0001 and not report["linked_libraries"] and not report["external_images"]
assert 9.90<=bounds[1][2]<9.93 and not report["unmaterialled_meshes"]
depsgraph = bpy.context.evaluated_depsgraph_get()
stairs=[]
for i in range(16):
    y = -5.61+(i+.5)*.2475
    z = 1.08+(i+1)*.1775
    for x in (.25,.50,.75):
        hit,point,_,_,obj,_=scene.ray_cast(depsgraph,(x,y,z+.06),(0,0,-1),distance=.15)
        head=scene.ray_cast(depsgraph,(x,y,z+.09),(0,0,1),distance=1.86)
        stairs.append({"tread":i+1,"x":x,"expected_z":z,"actual_z":point.z if hit else None,
                       "surface":obj.name if hit else None,"head_clear":not head[0],
                       "ok":hit and abs(point.z-z)<.01 and not head[0]})
report["main_stair_samples"]=stairs
report["main_stair_pass_count"]=sum(item["ok"] for item in stairs)
(out/"fresh_open.json").write_text(json.dumps(report,indent=2)+"\n")

selected=set(sys.argv[sys.argv.index("--")+1:]) if "--" in sys.argv else set()
if selected=={"reopen"}:
    sys.exit(0)

scene.world = bpy.data.worlds.new("Review daylight")
scene.world.use_nodes = True
background=scene.world.node_tree.nodes["Background"]
background.inputs[0].default_value=(.69,.78,.92,1)
background.inputs[1].default_value=.48

def add_light(name,kind,energy,rotation):
    data=bpy.data.lights.new(name,kind)
    data.energy=energy
    obj=bpy.data.objects.new(name,data)
    obj.rotation_euler=rotation
    scene.collection.objects.link(obj)
    return obj

add_light("Afternoon sun","SUN",2.1,(.60,-.50,-.47))
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.002))
ground=bpy.context.object
ground.name="Presentation ground only"
material=bpy.data.materials.new("Warm gray ground")
material.use_nodes=True
material.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.29,.31,.28,1)
ground.data.materials.append(material)
data=bpy.data.cameras.new("Evidence camera")
camera=bpy.data.objects.new(data.name,data)
scene.collection.objects.link(camera)
scene.camera=camera
scene.render.engine="CYCLES"
scene.cycles.samples=8
scene.cycles.use_denoising=True
scene.render.resolution_x=920
scene.render.resolution_y=650
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="JPEG"
scene.render.image_settings.quality=92
scene.view_settings.view_transform="AgX"
views = {
 "southwest_fowler":((-15,-22,6.6),(0,-1.4,4.25),38),
 "south_entry":((1,-19,3.25),(0,-5.6,2.98),47),
 "northwest_deck":((-13,14,7.4),(0,1,4.1),32),
 "northeast":((15,15,5.9),(.5,0,3.95),38),
 "roof":((9,-13,20),(0,-1,4),39),
 "vestibule":((3.36,-6.73,2.59),(-2.38,-6.41,2.14),17),
 "dining":((-.38,.37,2.63),(-2.58,2.66,2.29),19),
 "student_lounge":((3.36,2.98,2.66),(1.10,-.60,2.19),18),
 "pantry":((.63,4.01,2.64),(-2.97,5.11,2.22),17),
 "main_stair":((.49,-5.54,2.50),(.51,-2.67,3.58),18),
 "upper_kitchen":((-1.80,.97,5.60),(-3.14,2.71,4.94),17),
}
scene.render.filepath=""
meta={"sha256":hash_,"blender":bpy.app.version_string,"views":{}}
current=out/"render_meta.json"
if current.exists():
    prior=json.loads(current.read_text())
    if prior["sha256"]==hash_:
        meta["views"].update(prior["views"])
for name,(eye,target,lens) in views.items():
    if selected and name not in selected:
        continue
    camera.location=eye
    camera.rotation_euler=(Vector(target)-camera.location).to_track_quat("-Z","Y").to_euler()
    data.lens=lens
    scene.render.filepath=str(out/(name+".jpg"))
    bpy.ops.render.render(write_still=True)
    meta["views"][name]={"eye":eye,"target":target,"lens":lens,"cutaway":False}
    current.write_text(json.dumps(meta,indent=2)+"\n")
