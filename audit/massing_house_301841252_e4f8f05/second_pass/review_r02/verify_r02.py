# Independent verifier script (verifier-pika-r02): reopen saved asset, check gates, render closeups.
import bpy, json, os, math
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
ID = "massing_house_301841252_e4f8f05"
res = {}
res["scenes"] = [s.name for s in bpy.data.scenes]
res["collections"] = [c.name for c in bpy.data.collections]
res["root_present"] = ("AssetRoot_" + ID) in bpy.data.objects
res["libraries"] = len(bpy.data.libraries)
res["cameras_saved"] = len(bpy.data.cameras)
res["camera_objects"] = len([o for o in bpy.data.objects if o.type == 'CAMERA'])
res["images"] = len(bpy.data.images)
res["images_unpacked"] = [i.name for i in bpy.data.images if i.source == 'FILE' and not i.packed_file]
res["objects"] = len(bpy.data.objects)
res["mesh_objects"] = len([o for o in bpy.data.objects if o.type == 'MESH'])
res["light_objects"] = len([o for o in bpy.data.objects if o.type == 'LIGHT'])
coll = bpy.data.collections.get("Asset_" + ID)
res["objects_outside_asset_collection"] = [o.name for o in bpy.data.objects if coll and o.name not in coll.all_objects]
mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
res["bounds"] = [list(mn), list(mx)]
with open(os.path.join(OUT, "verify_gates.json"), "w") as f:
    json.dump(res, f, indent=2)

sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 1280
sc.render.resolution_y = 720
sc.render.film_transparent = False
w = bpy.data.worlds.new("VerifyWorld"); sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.55, 0.68, 0.85, 1); bg.inputs[1].default_value = 0.8
sd = bpy.data.lights.new("VerifySun", 'SUN'); sd.energy = 3.5
so = bpy.data.objects.new("VerifySun", sd); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(50), 0, math.radians(120))
gm = bpy.data.meshes.new("VerifyGround")
gm.from_pydata([(-400, 300, -0.02), (-150, 300, -0.02), (-150, 500, -0.02), (-400, 500, -0.02)], [], [(0, 1, 2, 3)])
go = bpy.data.objects.new("VerifyGround", gm); sc.collection.objects.link(go)
gmat = bpy.data.materials.new("VerifyGrass"); gmat.diffuse_color = (0.25, 0.4, 0.2, 1)
gmat.use_nodes = True
gmat.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.25, 0.4, 0.2, 1)
gm.materials.append(gmat)
cd = bpy.data.cameras.new("VerifyCam")
co = bpy.data.objects.new("VerifyCam", cd); sc.collection.objects.link(co)
sc.camera = co

views = {
    "v1_ne_corner_from_north": ((-275.6, 436.5, 3.0), (-274.6, 424.6, 5.0), 35),
    "v2_se_corner_from_east": ((-262.0, 384.0, 3.0), (-274.3, 383.2, 5.8), 35),
    "v3_entry_door_lanterns": ((-264.5, 404.0, 1.9), (-272.9, 404.0, 2.4), 45),
    "v4_north_gable_elevation": ((-280.0, 452.0, 5.0), (-280.0, 424.9, 5.0), 40),
    "v5_ne_corner_mid_oblique": ((-266.0, 433.0, 2.5), (-274.6, 424.0, 4.8), 50),
}
_only = os.environ.get("PIKA_VIEWS")
if _only:
    views = {k: v for k, v in views.items() if k in _only.split(",")}
for name, (loc, tgt, lens) in views.items():
    co.location = loc
    d = Vector(tgt) - Vector(loc)
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cd.lens = lens
    cd.clip_start = 0.05; cd.clip_end = 1000
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
print("VERIFY_DONE", json.dumps(res)[:2000])
