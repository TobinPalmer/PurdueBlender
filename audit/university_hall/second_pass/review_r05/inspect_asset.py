import bpy
import os, sys, json, math, hashlib
from mathutils import Vector

ASSET = "modular/buildings/university_hall.blend"
OUT_DIR = os.path.abspath("audit/university_hall/second_pass/review_r05")
os.makedirs(OUT_DIR, exist_ok=True)

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

digest = sha256_file(ASSET)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))

sc = bpy.context.scene
col = bpy.data.collections.get("Asset_university_hall")
all_cols = [c.name for c in bpy.data.collections]
all_scenes = [s.name for s in bpy.data.scenes]

unpacked_images = [
    {"name": img.name, "filepath": img.filepath}
    for img in bpy.data.images
    if img.source in {'FILE', 'SEQUENCE', 'MOVIE'} and img.packed_file is None
]
external_libs = [{"name": l.name, "filepath": l.filepath} for l in bpy.data.libraries]
text_scripts = [{"name": t.name, "use_module": t.use_module} for t in bpy.data.texts]

objs = list(col.all_objects) if col else []
dg = bpy.context.evaluated_depsgraph_get()

mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
mesh_objs = []
non_mesh_objs = []
total_verts = 0
total_faces = 0
materials_used = set()
missing_mat_objs = []
camera_visible_lights = []

for o in objs:
    if o.type == 'LIGHT':
        non_mesh_objs.append({"name": o.name, "type": o.type, "loc": [round(x, 3) for x in o.location], "visible_camera": o.visible_camera})
        if o.visible_camera:
            camera_visible_lights.append(o.name)
    elif o.type == 'MESH':
        mesh_objs.append(o)
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        total_verts += len(me.vertices)
        total_faces += len(me.polygons)
        for v in me.vertices:
            w = oe.matrix_world @ v.co
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
        oe.to_mesh_clear()
        mats = [m.name for m in o.data.materials if m is not None]
        if not mats:
            missing_mat_objs.append(o.name)
        for m in mats:
            materials_used.add(m)
    else:
        non_mesh_objs.append({"name": o.name, "type": o.type, "loc": [round(x, 3) for x in o.location]})

# Check structural plinth bounds vs GIS FID 213
manifest = json.load(open("modular/manifest.json"))
m_entry = [x for x in manifest["assets"] if x["id"] == "university_hall"][0]
ox, oy = m_entry["placement_origin_xy_m"]

fp = json.load(open("research/second_pass/buildings/university_hall/sources/purdue_footprint.json"))
gis_pts = []
for feat in fp.get("features", []):
    r = feat["geometry"].get("rings", feat["geometry"].get("coordinates"))[0]
    for lon, lat in r:
        x = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274)) - ox
        y = (lat - 40.4274) * 111040.0 - oy
        gis_pts.append((round(x, 3), round(y, 3)))

plinth = bpy.data.objects.get("Ext_LimestonePlinth")
plinth_bounds = None
if plinth:
    pmn = Vector((1e9, 1e9, 1e9)); pmx = Vector((-1e9, -1e9, -1e9))
    for c in plinth.bound_box:
        w = plinth.matrix_world @ Vector(c)
        pmn = Vector(map(min, pmn, w)); pmx = Vector(map(max, pmx, w))
    plinth_bounds = [[round(pmn.x, 3), round(pmx.x, 3)], [round(pmn.y, 3), round(pmx.y, 3)], [round(pmn.z, 3), round(pmx.z, 3)]]

root_obj = bpy.data.objects.get("AssetRoot_university_hall")
stray_objs = [o.name for o in bpy.data.objects if col and o.name not in {x.name for x in col.all_objects}]

report = {
    "asset_path": ASSET,
    "asset_sha256": digest,
    "scenes": all_scenes,
    "active_scene": sc.name,
    "collections": all_cols,
    "expected_collection_present": col is not None,
    "stray_objects_outside_collection": stray_objs,
    "asset_root": {
        "name": root_obj.name,
        "location": [round(x, 4) for x in root_obj.location],
        "rotation_deg": [round(math.degrees(x), 4) for x in root_obj.rotation_euler],
        "scale": [round(x, 4) for x in root_obj.scale],
    } if root_obj else None,
    "object_count": len(objs),
    "mesh_object_count": len(mesh_objs),
    "light_count": sum(1 for x in non_mesh_objs if x["type"] == "LIGHT"),
    "camera_visible_lights": camera_visible_lights,
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x, 4) for x in mn],
    "bounds_max": [round(x, 4) for x in mx],
    "size_m": [round(x, 4) for x in (mx - mn)],
    "plinth_bounds": plinth_bounds,
    "gis_fid213_bounds": [
        [min(p[0] for p in gis_pts), max(p[0] for p in gis_pts)],
        [min(p[1] for p in gis_pts), max(p[1] for p in gis_pts)],
    ],
    "unpacked_images": unpacked_images,
    "external_libraries": external_libs,
    "text_scripts": text_scripts,
    "missing_material_objs": missing_mat_objs,
    "materials_count": len(materials_used),
}

with open(os.path.join(OUT_DIR, "inspection_report.json"), "w") as f:
    json.dump(report, f, indent=2)

print("UH r05 INSPECTION:", json.dumps(report, indent=2))
