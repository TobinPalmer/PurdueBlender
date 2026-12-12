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
meshes=[obj for obj in asset.all_objects if obj.type=="MESH"]
deps=bpy.context.evaluated_depsgraph_get()
evaluated=[obj.evaluated_get(deps) for obj in meshes]
empties=[obj.name for obj in evaluated if not obj.data.polygons]
bounds=[obj.matrix_world@Vector(corner) for obj in evaluated if obj.data.polygons for corner in obj.bound_box]
low=[min(v[i] for v in bounds) for i in range(3)]
high=[max(v[i] for v in bounds) for i in range(3)]
canted=[obj for obj in evaluated if obj.name.startswith("UCH_CantedBay_Walls")]
letter=bpy.data.objects["UCH_PorteS_Letters"]
vertices=letter.data.vertices
letters=[min(v.co.x for v in vertices)-offset.x,max(v.co.x for v in vertices)-offset.x]
local_lantern_clearance=min(letters[0]-(34.8+.125),(39.75-.125)-letters[1])

def ray(name, a, b):
    origin=Vector(a)+offset
    diff=Vector(b)-Vector(a)
    obj=bpy.data.objects[name].evaluated_get(deps)
    inv=obj.matrix_world.inverted()
    hit,coordinate,_,_=obj.ray_cast(inv@origin,(inv.to_3x3()@diff).normalized(),distance=diff.length)
    return {"hit":bool(hit),"local_hit":list(obj.matrix_world@coordinate-offset) if hit else None}

report={
    "asset":p.name,"sha256":sha,"blender":bpy.app.version_string,"collection":asset.name,
    "world_bounds":[low,high],"local_bounds":[list(Vector(low)-offset),list(Vector(high)-offset)],
    "object_count":len(asset.all_objects),"mesh_count":len(meshes),
    "empty_evaluated_meshes":empties,"external_blend_libraries":[lib.filepath for lib in bpy.data.libraries],
    "external_image_paths":[im.filepath for im in bpy.data.images if im.source=="FILE" and not im.packed_file],
    "canted_bay_masonry_components":len(canted),"canted_bay_masonry_faces":sum(len(o.data.polygons) for o in canted),
    "porte_cochere_letter_clearance_min_m":round(local_lantern_clearance,4),
    "e_part_roof_at_skylight_probe":ray("UCH_EPart_Roof",(27.75,20.7,7.25),(27.75,20.7,5.8)),
    "e_part_roof_adjacent_slate_probe":ray("UCH_EPart_Roof",(27.75,18.7,7.25),(27.75,18.7,5.8)),
    "west_to_lobby_portal_probe":ray("UCH_SBody_Walls",(21.59,14.95,1.7),(20.9,14.95,1.7)),
    "east_to_vestibule_portal_probe":ray("UCH_EPart_Walls",(30.26,13.56,1.7),(29.24,13.56,1.7)),
    "r02_caps_removed": {
        "entry_vault": ray("UCH_EPart_Walls",(27.75,20.7,4.13),(27.75,20.7,2.51)),
        "south_wing": ray("UCH_SBody_Walls",(12.81,27.0,10.46),(12.81,27.0,3.10)),
        "north_wing": ray("UCH_NorthBlock_Walls",(6.86,95.0,16.61),(6.86,95.0,3.10)),
    },
    "glazing_masonry_clear": {
        "west_atrium": ray("UCH_SBody_Walls",(5.02,13.3,2.16),(5.68,13.3,2.16)),
        "east_entry": ray("UCH_EPart_Walls",(30.4,22.1,1.88),(29.54,22.1,1.88)),
        "north_guest": ray("UCH_NorthBlock_Walls",(13.02,119.7,14.2),(13.02,118.96,14.2)),
    },
    "grand_stair_level_and_inclined_routes": {
        "stair_start_south_body": ray("UCH_SBody_Walls",(17.62,9.10,1.88),(17.62,8.49,2.26)),
        "stair_start_c_link": ray("UCH_CLink_Walls",(17.62,9.10,1.88),(17.62,8.48,2.26)),
        "stair_landing_c_link": ray("UCH_CLink_Walls",(17.62,5.18,4.00),(17.62,4.23,4.00)),
        "stair_landing_block_a": ray("UCH_BlockA_Walls",(17.62,5.18,4.00),(17.62,4.23,4.00)),
    },
    "vestibule_roof_clear_under_vault": ray("UCH_Vestibule_Roof",(27.80,14.38,3.00),(27.80,14.38,5.81)),
    "vestibule_roof_retained_outside": ray("UCH_Vestibule_Roof",(31.64,14.38,7.01),(31.64,14.38,3.3)),
    "glass_transmission": [n.inputs["Transmission Weight"].default_value for n in bpy.data.materials[
        "UCH_Glass"].node_tree.nodes if n.bl_idname=="ShaderNodeBsdfPrincipled"][0],
    "interior_collections":{child.name:len(child.all_objects) for child in asset.children},
}
report["hidden_bar_opening_rays"] = [
    {"x":x,"z":z,"blockers":[name for name in ("West atrium short north return","West atrium north header","West atrium short charcoal base") if ray(name,(x,19.68,z),(x,20.18,z))["hit"]]}
    for x in (6.86,7.35,8.0,8.65,9.2,9.69)
    for z in (.15,.65,1.25,1.85,2.5)
]
assert not any(r["blockers"] for r in report["hidden_bar_opening_rays"])
(root/"reopen_report.json").write_text(json.dumps(report,indent=2))
assert not empties and not report["external_blend_libraries"] and not report["external_image_paths"]
assert low[0]>230 and high[1]<-160 and len(canted)==1
assert local_lantern_clearance>.12
assert not report["e_part_roof_at_skylight_probe"]["hit"] and report["e_part_roof_adjacent_slate_probe"]["hit"]
assert not any(item["hit"] for item in report["r02_caps_removed"].values())
assert not any(item["hit"] for item in report["glazing_masonry_clear"].values())
assert not any(item["hit"] for item in report["grand_stair_level_and_inclined_routes"].values())
assert not report["vestibule_roof_clear_under_vault"]["hit"] and report["vestibule_roof_retained_outside"]["hit"]
assert report["glass_transmission"]==1.0
assert not report["west_to_lobby_portal_probe"]["hit"] and not report["east_to_vestibule_portal_probe"]["hit"]
(root/"reopen_report.json").write_text(json.dumps(report,indent=2))

args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
if args==["verify"]:
    raise SystemExit
mode=args[0] if args else "all"
scene=bpy.context.scene
scene.render.engine="CYCLES"
scene.cycles.samples=15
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
folder=root/"renders"
folder.mkdir(exist_ok=True)
exterior={
    "01_grant_st_hero":((119,9,44),(20,55,7),30,None,960,715),
    "02_entrance":((52,3.2,4.7),(34,15,3.7),42,None,900,630),
    "03_west_and_canted_bay":((-103,12,38),(12,60,7),40,None,920,715),
    "04_north_courtyard":((62,123,31),(17,94,8),52,None,850,620),
    "05_roof":((20,60,167),(20,60,0),None,136,710,950),
    "06_west_patio":((-1.0,18.6,3.16),(8.65,6.30,4.0),23,None,870,630),
    "06_canted_bay":((-7,4.9,4.5),(4.3,2.12,5.57),42,None,660,800),
}
interior={
    "07_fireplace_lounge":((27.85,15.41,1.61),(27.03,21.67,2.97),21,None,900,710),
    "07a_lounge_skylight":((27.89,17.92,1.64),(27.0,22.0,2.92),18,None,900,710),
    "08_reception_and_bookcase":((18.86,12.48,1.69),(18.66,19.30,3.44),22,None,830,760),
    "09_west_atrium":((8.89,19.08,1.71),(6.6,14.2,2.85),21,None,900,690),
    "10_hidden_bar":((8.51,19.46,1.67),(8.64,22.61,1.50),19,None,850,650),
    "11_grand_south_stair":((17.6,13.64,1.61),(17.56,4.82,2.82),26,None,850,650),
    "12_bay_suite":((28.31,42.35,1.62),(30.67,44.91,1.05),21,None,850,650),
    "13_guestroom_cutaway":((32,53,17),(26.57,51.5,6.7),36,None,850,650),
}
for label,(pos,target,lens,scale,sizex,sizey) in (exterior|interior).items():
    if mode=="ext" and label not in exterior or mode=="int" and label not in interior:
        continue
    if mode not in ("all","ext","int") and label not in args:
        continue
    if label=="13_guestroom_cutaway":
        for o in asset.objects:
            if any(s in o.name for s in ("Walls","Roof","Mansard","Frame","Glass","_Stone","Gable","Coping")):
                if o.type=="MESH" and sum(v.co.y for v in o.data.vertices)/len(o.data.vertices)-offset.y>35:
                    o.hide_render=True
        for child in asset.children:
            for ob in child.objects:
                if any(s in ob.name for s in ("ceiling","ceiling","ceiling trim")) and "L03" in child.name:
                    ob.hide_render=True
        l03=next(c for c in asset.children if "L03" in c.name)
        l04=next(c for c in asset.children if "L04" in c.name)
        l05=next(c for c in asset.children if "L05" in c.name)
        l04.hide_render=True
        l05.hide_render=True
    cam.location=Vector(pos)+offset
    cam.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat("-Z","Y").to_euler()
    if lens:
        camd.type="PERSP"
        camd.lens=lens
    else:
        camd.type="ORTHO"
        camd.ortho_scale=scale
    scene.render.resolution_x=sizex
    scene.render.resolution_y=sizey
    scene.render.filepath=str(folder/(label+".jpg"))
    bpy.ops.render.render(write_still=True)
