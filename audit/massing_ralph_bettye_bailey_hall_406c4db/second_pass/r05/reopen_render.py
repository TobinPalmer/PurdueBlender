"""Bailey Hall R05 exact fresh-open checks and evidence views."""
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

folder=Path(__file__).resolve().parent
source=Path(bpy.data.filepath)
asset=bpy.data.collections["Asset_massing_ralph_bettye_bailey_hall_406c4db"]
scene=bpy.context.scene
deps=bpy.context.evaluated_depsgraph_get()
schema={}
exec(compile((folder/"geom.py").read_text(),str(folder/"geom.py"),"exec"),schema)
ring=schema["V"]
members=[o.evaluated_get(deps) for o in asset.all_objects if o.type=="MESH"]
bounds=[o.matrix_world@Vector(c) for o in members if o.data.polygons for c in o.bound_box]
mesh_names=["BALY_Main_Walls","BALY_HighBay_Walls","BALY_Well_Walls"]
at_grade=[o.matrix_world@v.co for o in members if o.name in mesh_names for v in o.data.vertices if abs(v.co.z)<1e-5]

def ray(name,p,q):
    obj=bpy.data.objects[name].evaluated_get(deps)
    inv=obj.matrix_world.inverted()
    orig=inv@Vector(p)
    delta=inv@Vector(q)-orig
    hit,v,_,_=obj.ray_cast(orig,delta.normalized(),distance=delta.length)
    return {"hit":bool(hit),"point":list(obj.matrix_world@v) if hit else None}

probes={
 "west exterior masonry doorway":ray("BALY_Main_Walls",(-11.50,8.20,1.70),(-10.55,8.20,1.70)),
 "south exterior masonry doorway":ray("BALY_Main_Walls",(-.82,-16.09,1.68),(-.82,-15.13,1.68)),
 "east Smith exterior masonry doorway":ray("BALY_HighBay_Walls",(14.17,-4.23,1.61),(13.31,-4.23,1.61)),
 "east service exterior masonry doorway":ray("BALY_Well_Walls",(14.21,-10.64,1.61),(13.38,-10.64,1.61)),
 "Smith internal north leaf C frame":ray("BALY_Main_Walls",(.98,4.40,1.66),(1.96,4.40,1.66)),
 "Smith internal north leaf rehearsal frame":ray("BALY_HighBay_Walls",(.98,4.40,1.66),(1.96,4.40,1.66)),
 "north curtain wall lower vision":ray("BALY_Main_Walls",(-1.68,18.52,2.31),(-1.68,17.63,2.31)),
 "north curtain wall upper vision":ray("BALY_Main_Walls",(-1.68,18.52,7.28),(-1.68,17.63,7.28)),
 "Hazleton stair head clearance":ray("BALY second-floor C plate",(-2.38,16.48,5.11),(-2.38,16.48,4.62)),
 "South stair head clearance":ray("BALY second-floor C plate",(5.52,-7.68,5.11),(5.52,-7.68,4.62)),
 "Smith high bay no upper slab":ray("BALY second-floor C plate",(8.23,1.42,5.11),(8.23,1.42,4.62)),
 "Upper west floor present":ray("BALY second-floor C plate",(-8.24,10.53,5.11),(-8.24,10.53,4.62)),
 "Hazleton landing present":ray("Hazleton north half landing",(-2.24,17.55,3.30),(-2.24,17.55,2.41)),
 "West threshold present":ray("West entrance flush threshold",(-10.90,8.22,.91),(-10.90,8.22,.51)),
 "South threshold ramp present":ray("South entry upward floor transition",(-.92,-15.71,.69),(-.92,-15.71,.09)),
}
for x,label in ((-2.15,"W5"),(1.92,"W6"),(4.57,"W7")):
    for obj in ("BALY_Main_Walls","BALY_SouthRecessInfill"):
        probes["South F2 "+label+" "+obj]=ray(obj,(x,-16.91,7.05),(x,-15.63,7.05))

room_centers={
    "BALY 117 Smith High-Bay Rehearsal":(6.30,.30),
    "BALY 118 Linda Rohrman Rehearsal":(-7.40,.50),
    "BALY 128A Luhman Handbell Rehearsal":(-7.89,-11.0),
    "BALY 128 Small Rehearsal":(-9.82,-7.30),
}
room_checks={}
for collection,(x,y) in room_centers.items():
    room=asset.children[collection]
    floor=next(obj for obj in room.objects if obj.name.startswith("Resilient rehearsal floor"))
    ceiling=next(obj for obj in room.objects if obj.name.startswith("Rehearsal acoustic ceiling"))
    room_checks[collection]={
        "floor":ray(floor.name,(x,y,1.10),(x,y,.40)),
        "ceiling":ray(ceiling.name,(x,y,7.10),(x,y,3.95)),
    }
graded_transitions={
    "Smith east egress threshold transition":((13.92,-4.22),(12.72,-4.22)),
    "Mechanical east service threshold transition":((13.95,-10.65),(12.72,-10.65)),
    "South entry upward floor transition":((-.92,-15.73),(-.92,-13.49)),
}
threshold_profiles={}
for transition,points in graded_transitions.items():
    threshold_profiles[transition]=[ray(transition,(*pt,.76),(*pt,.12)) for pt in points]
shape={
 "asset":source.name,"sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
 "blender":bpy.app.version_string,"collection":asset.name,"revision":asset.get("BALY revision"),
 "local_bound":[[min(v[k] for v in bounds) for k in range(3)],[max(v[k] for v in bounds) for k in range(3)]],
 "origin":list(bpy.data.objects["AssetRoot"].matrix_world.translation),
 "open_vision_and_floor_probes":probes,
 "source_gis_ring_vertices":len(ring),
 "gis_ring_max_distance_m":max(min(math.hypot(v.x-x,v.y-y) for v in at_grade) for x,y in ring),
 "empty_meshes":[o.name for o in members if not o.data.polygons],
 "rehearsal_room_clear_heights":room_checks,
 "graded_threshold_profiles":threshold_profiles,
 "external_libraries":[lib.filepath for lib in bpy.data.libraries],
 "unpacked_images":[im.filepath for im in bpy.data.images if im.source=="FILE" and not im.packed_file],
 "interior_collections":{c.name:len(c.all_objects) for c in asset.children},
}
(folder/"reopen_report.json").write_text(json.dumps(shape,indent=2)+"\n")
assert shape["gis_ring_max_distance_m"]<.000025
assert not shape["empty_meshes"] and not shape["external_libraries"] and not shape["unpacked_images"]
failures=[name for name,r in probes.items() if r["hit"]!=(" present" in name)]
assert not failures,failures
for room,tests in room_checks.items():
    assert all(r["hit"] for r in tests.values()),room
    clear=tests["ceiling"]["point"][2]-tests["floor"]["point"][2]
    assert clear > (5.95 if "High-Bay" in room else 3.85), (room,clear)
for name,(low,high) in threshold_profiles.items():
    assert low["hit"] and high["hit"] and low["point"][2]<.214 and high["point"][2]>.60,name
opts=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
if opts==["verify"]:
    raise SystemExit
mode=opts[0] if opts else "all"
scene.render.engine="CYCLES"
scene.cycles.samples=14
scene.cycles.use_denoising=True
scene.cycles.transparent_max_bounces=12
scene.cycles.transmission_bounces=9
scene.cycles.max_bounces=8
scene.render.image_settings.file_format="JPEG"
scene.render.image_settings.quality=93
scene.render.threads_mode="FIXED"
scene.render.threads=6
scene.view_settings.view_transform="AgX"
world=bpy.data.worlds.new("BALY review sky")
world.use_nodes=True
world.node_tree.nodes.get("Background").inputs[0].default_value=(.65,.75,.94,1)
world.node_tree.nodes.get("Background").inputs[1].default_value=.58
scene.world=world
for obj in list(scene.objects):
    if obj.name not in asset.all_objects and obj.type in {"MESH","LIGHT"}:
        obj.hide_render=True
bpy.ops.mesh.primitive_plane_add(size=410,location=(0,0,-.018))
ground=bpy.context.object
mat=bpy.data.materials.new("BALY review lawn")
mat.use_nodes=True
mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.146,.17,.105,1)
ground.data.materials.append(mat)
light=bpy.data.lights.new("BALY review sun","SUN")
light.energy=2.5
light.angle=.18
sun=bpy.data.objects.new(light.name,light)
scene.collection.objects.link(sun)
sun.rotation_euler=(math.radians(32),math.radians(-27),math.radians(154))
cam_data=bpy.data.cameras.new("BALY exact view")
cam=bpy.data.objects.new(cam_data.name,cam_data)
scene.collection.objects.link(cam)
scene.camera=cam
renders=folder/"renders"
renders.mkdir(exist_ok=True)
outside={
    "01_northwest_hero":((-41,49,24),(0,0,4.0),43,None,920,700),
    "02_west_entrance":((-31,8.18,4.1),(-10.6,8.17,3.58),40,None,810,680),
    "03_north_curtainwall":((-5,41,5.3),(-.55,18.2,5.28),43,None,880,640),
    "04_south_canopy":((-4,-42,13.2),(2,-16.25,4.63),41,None,900,640),
    "05_east_high_bay":((40,2.8,12),(9.5,0,3.9),31,None,880,650),
    "06_roof_and_ahu":((24,-30,43),(1,-3,5),45,None,850,750),
}
inside={
    "07_deufel_lobby":((-7.45,8.18,2.20),(-1.64,13.43,2.46),23,None,890,670),
    "07a_reception_desk":((-7.84,9.37,2.21),(-4.29,7.62,2.28),23,None,870,665),
    "08_hazleton_stair":((-.96,10.87,2.21),(-1.53,16.56,3.67),23,None,880,700),
    "09_smith_rehearsal":((4.03,-2.65,2.28),(10.08,2.27,3.05),22,None,890,670),
    "10_rohrman_rehearsal":((-5.22,3.55,2.13),(-9.32,-2.80,2.64),22,None,880,650),
    "11_luhman_handbells":((-4.10,-10.32,2.13),(-8.97,-13.15,2.38),23,None,880,650),
    "12_stewart_lounge":((-7.03,12.78,2.22),(-10.34,16.92,2.65),22,None,860,650),
    "13_history_gallery":((-.91,2.44,2.19),(-.91,-10.48,2.19),23,None,860,665),
    "14_first_floor_cutaway":((-31,-24,42),(-.50,.50,.61),40,None,920,735),
}
for key,(pos,aim,lens,scale,px,py) in (outside|inside).items():
    if mode=="ext" and key not in outside or mode=="int" and key not in inside:
        continue
    if mode not in ("all","ext","int") and key not in opts:
        continue
    if key=="14_first_floor_cutaway":
        for obj in list(asset.all_objects):
            if obj and obj.type=="MESH" and (
                obj.name.startswith(("BALY_Main","BALY_HighBay","BALY_Roof","BALY_Well","BALY_SouthRecess","BALY second-floor"))
                or any(tag in obj.name.lower() for tag in ("ceiling","diffuser","spandrel backing"))
            ):
                obj.hide_render=True
        groups=[c for c in asset.children if "second-floor office" in c.name]
        for group in groups:
            group.hide_render=True
    cam.location=pos
    cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam_data.type="PERSP" if lens else "ORTHO"
    if lens:
        cam_data.lens=lens
    else:
        cam_data.ortho_scale=scale
    scene.render.resolution_x=px
    scene.render.resolution_y=py
    scene.render.filepath=str(renders/(key+".jpg"))
    bpy.ops.render.render(write_still=True)
