import bpy, os, json, math, hashlib
from mathutils import Vector

ASSET = "modular/buildings/stanley_coulter_hall.blend"
OUT_DIR = os.path.abspath("audit/stanley_coulter_hall/second_pass/review_r05")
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
col = bpy.data.collections.get("Asset_stanley_coulter_hall")
objs = list(col.all_objects) if col else []
stray = [o.name for o in bpy.data.objects if col is None or o.name not in col.all_objects]
dg = bpy.context.evaluated_depsgraph_get()

mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
mesh_objs = []; lights = []; cams = []; missing_mat = []; mats_used = set()
total_verts = 0; total_faces = 0; obj_summaries = []

for o in objs:
    if o.type == 'MESH':
        mesh_objs.append(o)
        oe = o.evaluated_get(dg); me = oe.to_mesh()
        nv = len(me.vertices); nf = len(me.polygons)
        total_verts += nv; total_faces += nf
        omn = Vector((1e9, 1e9, 1e9)); omx = Vector((-1e9, -1e9, -1e9))
        for v in me.vertices:
            w = oe.matrix_world @ v.co
            omn = Vector(map(min, omn, w)); omx = Vector(map(max, omx, w))
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
        oe.to_mesh_clear()
        ms = [m.name for m in o.data.materials if m]
        if not ms: missing_mat.append(o.name)
        mats_used.update(ms)
        obj_summaries.append({"name": o.name, "verts": nv, "faces": nf, "min": [round(x,3) for x in omn], "max": [round(x,3) for x in omx], "materials": ms})
    elif o.type == 'LIGHT':
        lights.append({"name": o.name, "visible_camera": bool(o.visible_camera), "visible_glossy": bool(o.visible_glossy), "visible_transmission": bool(o.visible_transmission)})
    elif o.type == 'CAMERA':
        cams.append(o.name)

unpacked = [i.name for i in bpy.data.images if i.source in {'FILE','SEQUENCE','MOVIE'} and i.packed_file is None]
ext_libs = [l.filepath for l in bpy.data.libraries]
text_scripts = [t.name for t in bpy.data.texts]
root_obj = bpy.data.objects.get("AssetRoot_stanley_coulter_hall")

manifest = json.load(open("modular/manifest.json"))
m_entry = [x for x in manifest["assets"] if x["id"] == "stanley_coulter_hall"][0]

report = {
    "asset_path": ASSET,
    "asset_sha256": digest,
    "scenes": [s.name for s in bpy.data.scenes],
    "active_scene": sc.name,
    "collections": [c.name for c in bpy.data.collections],
    "expected_collection_present": col is not None,
    "stray_objects_outside_collection": stray,
    "asset_root": {
        "name": root_obj.name, "loc": [round(x,4) for x in root_obj.location],
        "rot_deg": [round(math.degrees(x),4) for x in root_obj.rotation_euler],
        "scale": [round(x,4) for x in root_obj.scale]
    } if root_obj else None,
    "object_count": len(objs),
    "mesh_object_count": len(mesh_objs),
    "native_light_count": len(lights),
    "camera_visible_lights": [l["name"] for l in lights if l["visible_camera"]],
    "glossy_visible_lights": [l["name"] for l in lights if l["visible_glossy"]],
    "transmission_visible_lights": [l["name"] for l in lights if l["visible_transmission"]],
    "cameras_in_asset": cams,
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x,4) for x in mn],
    "bounds_max": [round(x,4) for x in mx],
    "size_m": [round(x,4) for x in (mx - mn)],
    "manifest_local_bounds": m_entry["local_bounds_m"],
    "unpacked_images": unpacked,
    "external_libraries": ext_libs,
    "text_scripts": text_scripts,
    "missing_material_objs": missing_mat,
    "materials_count": len(mats_used),
    "object_names": [s["name"] for s in obj_summaries],
}
with open(os.path.join(OUT_DIR, "inspection_report.json"), "w") as f:
    json.dump(report, f, indent=2)
print("SC r05 INSPECTION:", json.dumps(report, indent=2))
