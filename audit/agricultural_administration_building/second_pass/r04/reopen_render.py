"""Fresh-open audit and render of the staged AGAD building, with transient review cameras."""
import ast
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

folder=Path(__file__).resolve().parent
blend=Path(bpy.data.filepath)
asset=bpy.data.collections["Asset_agricultural_administration_building"]
scene=bpy.context.scene
deps=bpy.context.evaluated_depsgraph_get()
geometries=[obj.evaluated_get(deps) for obj in asset.all_objects if obj.type=="MESH"]
bounds=[o.matrix_world@Vector(p) for o in geometries if len(o.data.polygons) for p in o.bound_box]
shell=bpy.data.objects["AGAD_GIS_outline_primary_shell"]
spec=ast.parse((folder.parent/"r03"/"build_exterior.py").read_text())
ring=next(ast.literal_eval(entry.value) for entry in spec.body if isinstance(entry,ast.Assign)
          and any(isinstance(t,ast.Name) and t.id=="RING" for t in entry.targets))
floor_ring=[p.co for p in shell.data.vertices if abs(p.co.z)<1e-5]
def ring_dist(a,b):
    return max(min(math.hypot(p[0]-q[0],p[1]-q[1]) for q in b) for p in a)

def ray(name,p,q):
    ob=bpy.data.objects[name].evaluated_get(deps)
    inverse=ob.matrix_world.inverted()
    origin,end=inverse@Vector(p),inverse@Vector(q)
    hit,x,normal,index=ob.ray_cast(origin,(end-origin).normalized(),distance=(end-origin).length)
    return {"hit":bool(hit),"coord":list(ob.matrix_world@x) if hit else None}

report={
    "asset":blend.name,
    "revision":asset.get("AGAD release"),
    "sha256":hashlib.sha256(blend.read_bytes()).hexdigest(),
    "blender":bpy.app.version_string,
    "asset_collection":asset.name,
    "asset_basis":[list(row) for row in bpy.data.objects["AssetRoot"].matrix_world],
    "bounds":[[min(n[i] for n in bounds) for i in range(3)], [max(n[i] for n in bounds) for i in range(3)]],
    "external_libraries":[lib.filepath for lib in bpy.data.libraries],
    "external_images":[im.filepath for im in bpy.data.images if im.source=="FILE" and not im.packed_file],
    "asset_meshes":len(geometries),
    "empty_evaluated_meshes":[o.name for o in geometries if not o.data.polygons],
    "footprint":{"count":len(floor_ring),"source_count":len(ring),"max_m":max(ring_dist(ring,floor_ring),ring_dist(floor_ring,ring))},
    "no_opaque_glazing_backup":bpy.data.objects.get("AGAD_Interior_Backing") is None,
    "probes":{
        "east_storefront_base":ray("AGAD_GIS_outline_primary_shell",(29.29,4.37,1.24),(28.33,4.37,1.24)),
        "east_storefront_head":ray("AGAD_Brick_Walls",(29.29,4.37,3.22),(27.78,4.37,3.22)),
        "north_arch":ray("AGAD_Brick_Walls",(-1.98,15.04,9.04),(-1.98,13.45,9.04)),
        "n_portal_raise_stone":ray("AGAD_GIS_outline_primary_shell",(-1.98,15.0,2.19),(-1.98,13.45,2.19)),
        "east_stair_f01_void":ray("AGAD floor 01 structural slab",(27.79,4.36,3.4),(27.79,4.36,2.14)),
        "east_stair_f02_void":ray("AGAD floor 02 structural slab",(27.79,4.36,8.0),(27.79,4.36,7.03)),
        "west_stair_f02_void":ray("AGAD floor 02 structural slab",(-31.34,6.03,8.0),(-31.34,6.03,7.03)),
        "attic_central_stair_void":ray("AGAD floor 03 structural slab",(-2.06,-1.68,13.25),(-2.06,-1.68,11.80)),
        "hageman_entry":ray("Hageman glazed corridor wall",(-26.70,7.13,3.71),(-26.70,7.81,3.71)),
        "upper_slab_present":ray("AGAD floor 02 structural slab",(12.43,9.6,8.0),(12.43,9.6,7.03)),
        "upper_shell_solid_caps_removed":ray("AGAD_Brick_Walls",(12.43,9.6,14.0),(12.43,9.6,2.30)),
    },
    "open_inner_vestibules": {
        "north_eye_height": {
            obj.name:ray(obj.name,(-2.06,12.35,3.81),(-2.06,11.08,3.81))
            for obj in asset.all_objects if obj.type=="MESH" and obj.name.startswith("North inner vestibule")
        },
        "east_eye_height": {
            obj.name:ray(obj.name,(27.10,4.32,1.64),(25.75,4.32,1.64))
            for obj in asset.all_objects if obj.type=="MESH" and obj.name.startswith("East inner vestibule")
        },
    },
    "lateral_stair_landings": {
        name:ray(name,p,q) for name,p,q in [
            ("West stair path landing",(-29.86,5.83,3.03),(-29.86,5.83,2.19)),
            ("West stair path landing.001",(-29.86,5.83,8.01),(-29.86,5.83,7.11)),
            ("East stair path landing",(24.64,4.38,3.03),(24.64,4.38,2.19)),
            ("East stair path landing.001",(24.64,4.38,8.01),(24.64,4.38,7.11)),
        ]
    },
    "structural_floors":{o.name:max(v.co.z for v in o.data.vertices)
                         for o in geometries if "structural slab" in o.name or o.name=="B lower-level walking surface"},
    "interior_collections":{c.name:len(c.all_objects) for c in asset.children},
}
(folder/"reopen_report.json").write_text(json.dumps(report,indent=2)+"\n")
assert len(floor_ring)==24 and report["footprint"]["max_m"]<.00001
assert not report["external_libraries"] and not report["external_images"]
assert not report["empty_evaluated_meshes"] and report["no_opaque_glazing_backup"]
assert all(v["hit"]==(name=="upper_slab_present") for name,v in report["probes"].items()), report["probes"]
assert all(checks and not any(v["hit"] for v in checks.values()) for checks in report["open_inner_vestibules"].values())
assert all(v["hit"] for v in report["lateral_stair_landings"].values())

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
world=bpy.data.worlds.new("AGAD review sky")
world.use_nodes=True
world.node_tree.nodes.get("Background").inputs[0].default_value=(.65,.75,.94,1)
world.node_tree.nodes.get("Background").inputs[1].default_value=.58
scene.world=world
for obj in list(scene.objects):
    if obj.name not in asset.all_objects and obj.type in {"MESH","LIGHT"}:
        obj.hide_render=True
bpy.ops.mesh.primitive_plane_add(size=410,location=(0,0,-.084))
ground=bpy.context.object
mat=bpy.data.materials.new("AGAD review lawn")
mat.use_nodes=True
mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.146,.17,.105,1)
ground.data.materials.append(mat)
light=bpy.data.lights.new("AGAD review sun","SUN")
light.energy=2.5
light.angle=.18
sun=bpy.data.objects.new(light.name,light)
scene.collection.objects.link(sun)
sun.rotation_euler=(math.radians(32),math.radians(-27),math.radians(154))
cam_data=bpy.data.cameras.new("AGAD exact view")
cam=bpy.data.objects.new(cam_data.name,cam_data)
scene.collection.objects.link(cam)
scene.camera=cam
renders=folder/"renders"
renders.mkdir(exist_ok=True)
outside={
    "01_north_hero":((32,78,34),(-2,2,7),39,None,970,680),
    "02_north_elevation":((-1.95,84,9.7),(-1.95,8,9.7),None,72,935,610),
    "03_north_portal":((-.26,35,4.4),(-1.98,14.55,8.25),34,None,760,790),
    "04_east_AGAD3":((48.2,4.75,4.80),(28.45,4.28,5.82),33,None,780,790),
    "05_south_courtyard":((-6.2,-43.6,17.1),(-1.9,-3.2,7.2),32,None,900,670),
    "06_west_terrace":((-55,-17.8,16.6),(-25.5,-1.5,7),36,None,880,670),
    "07_roof":((-1.4,-1.6,115),(-1.4,-1.6,0),None,73,880,700),
}
inside={
    "08_formal_vestibule":((-3.01,13.99,3.29),(-1.92,8.21,3.39),22,None,800,650),
    "08a_formal_gallery":((-2.28,11.48,4.19),(-2.09,6.27,3.94),22,None,800,650),
    "09_arched_conference_room":((-6.93,8.38,9.15),(-.20,12.80,9.72),23,None,870,665),
    "10_hageman_center":((-32.28,9.81,4.18),(-22.29,13.28,4.60),23,None,860,650),
    "11_east_stair":((27.59,5.95,4.21),(25.70,3.16,5.77),22,None,800,680),
    "12_dean_suite":((16.49,10.35,4.11),(23.84,12.14,4.56),26,None,830,650),
    "13_upper_floor_cutaway":((-35.6,25.9,49.8),(0.0,0,7.47),33,None,945,720),
}
for key,(pos,aim,lens,scale,px,py) in (outside|inside).items():
    if mode=="ext" and key not in outside or mode=="int" and key not in inside:
        continue
    if mode not in ("all","ext","int") and key not in opts:
        continue
    if key=="13_upper_floor_cutaway":
        for ob in list(asset.all_objects):
            if ob is not None and any(tag in ob.name for tag in ("Roof","roof","floor 03","ceiling","diffuser","troffers",
                                              "Attic","AGAD_Cornice","AGAD_Limestone_Trim","AGAD_Brick_Walls","AGAD_Glass","AGAD_Blinds")):
                ob.hide_render=True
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
