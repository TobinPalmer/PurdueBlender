import bpy, os, json, math, hashlib
from mathutils import Vector

BLEND_PATH = "modular/buildings/beering_hall.blend"
OUT_DIR = os.path.abspath("audit/beering_hall/second_pass/review_r07")
REND_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(REND_DIR, exist_ok=True)

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

digest = sha256(BLEND_PATH)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
sc = bpy.context.scene
col = bpy.data.collections.get("Asset_beering_hall")
all_objs = list(bpy.data.objects)
col_objs = list(col.all_objects) if col else []

dg = bpy.context.evaluated_depsgraph_get()
mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
total_verts = 0; total_faces = 0
glass_faces = []
for o in col_objs:
    if o.type == 'MESH':
        oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = oe.matrix_world
        nmat = mw.to_3x3().inverted_safe().transposed()
        for v in me.vertices:
            w = mw @ v.co
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
        total_verts += len(me.vertices); total_faces += len(me.polygons)
        mat_names = [m.name if m else "NONE" for m in o.data.materials]
        if "ext" in o.name.lower():
            for poly in me.polygons:
                if poly.area < 0.15: continue
                mname = mat_names[poly.material_index] if poly.material_index < len(mat_names) else "NONE"
                if ("glass" in mname.lower() or "glaz" in mname.lower()) and "spandrel" not in mname.lower():
                    verts = [mw @ me.vertices[vi].co for vi in poly.vertices]
                    glass_faces.append({"obj": o.name, "n": (nmat @ poly.normal).normalized(), "center": sum(verts, Vector((0,0,0)))/len(verts)})
        oe.to_mesh_clear()

blocked = []
for gf in glass_faces:
    for sign in (1.0, -1.0):
        origin = gf["center"] + gf["n"] * (0.04 * sign)
        hit, loc, norm, idx, hit_obj, _ = sc.ray_cast(dg, origin, gf["n"] * sign, distance=0.25)
        if hit and hit_obj and hit_obj.type == 'MESH':
            hm = hit_obj.data.materials[hit_obj.data.polygons[idx].material_index].name if (idx < len(hit_obj.data.polygons) and hit_obj.data.polygons[idx].material_index < len(hit_obj.data.materials) and hit_obj.data.materials[hit_obj.data.polygons[idx].material_index]) else "NONE"
            if not any(k in hm.lower() for k in ("glass", "glaz", "mullion", "frame", "bronze", "aluminum", "metal")):
                blocked.append({"obj": gf["obj"], "hit": hit_obj.name, "mat": hm})
                break

audit = {
    "asset_path": BLEND_PATH,
    "asset_sha256": digest,
    "scene_name": sc.name,
    "collection_name": col.name if col else None,
    "total_scene_objects": len(all_objs),
    "objects_in_collection": len(col_objs),
    "objects_outside_collection": [o.name for o in all_objs if o not in col_objs],
    "cameras_in_asset": [o.name for o in col_objs if o.type == 'CAMERA'],
    "lights_in_asset": [o.name for o in col_objs if o.type == 'LIGHT'],
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x, 4) for x in mn],
    "bounds_max": [round(x, 4) for x in mx],
    "external_libraries": [l.filepath for l in bpy.data.libraries],
    "images": [{"name": i.name, "packed": bool(i.packed_file)} for i in bpy.data.images],
    "texts": [t.name for t in bpy.data.texts],
    "ext_glass_checked": len(glass_faces),
    "blocked_ext_glass_count": len(blocked),
    "blocked_samples": blocked[:10]
}
with open(os.path.join(OUT_DIR, "geometry_audit.json"), "w") as f:
    json.dump(audit, f, indent=2)
print("BRNG_R07_AUDIT:", digest, "OBJS:", len(all_objs), len(col_objs), "BLOCKED:", len(blocked))

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 16
sc.cycles.use_denoising = True
try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.cycles.max_bounces = 5
sc.render.resolution_x = 800
sc.render.resolution_y = 500
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.view_settings.exposure = -0.30

w = bpy.data.worlds.new('V2_World'); w.use_nodes = True
nt = w.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value = (0.64, 0.74, 0.87, 1.0); bg.inputs[1].default_value = 0.70
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(bg.outputs[0], out.inputs[0])
sc.world = w

sun_d = bpy.data.lights.new('V2_Sun', 'SUN')
sun_d.energy = 2.6; sun_d.angle = math.radians(2)
sun = bpy.data.objects.new('V2_Sun', sun_d)
sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(48), 0, math.radians(38))

bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -0.02))
g = bpy.context.active_object; g.name = 'V2_Ground'
gm = bpy.data.materials.new('V2_GroundMat'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.34, 0.31, 1)
g.data.materials.append(gm)

def set_cam(loc, target, lens=35):
    for o in list(sc.objects):
        if o.name.startswith('V2_Cam'): bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new('V2_Cam'); cd.lens = lens; cd.clip_start = 0.1; cd.clip_end = 2000
    c = bpy.data.objects.new('V2_Cam', cd); sc.collection.objects.link(c)
    c.location = Vector(loc)
    c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = c

def render(name):
    sc.render.filepath = os.path.join(REND_DIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("BRNG_R07_RENDERED:", name)

# Exterior regression checks
set_cam((62.0, -14.0, 29.0), (31.0, 12.0, 21.0), lens=42)
render("ext_closeup_rotunda_east")

set_cam((10.0, -12.0, 32.0), (-13.0, 14.0, 28.0), lens=45)
render("ext_closeup_penthouse_east")

# Exact 3 interior fix probes (100% native lighting!)
sc.view_settings.exposure = 0.0
set_cam((24.0, 10.5, 13.9), (34.0, 10.5, 13.7), lens=24)
render("probe_f4_se_curved_suite")

set_cam((12.0, 10.5, 26.2), (-16.0, 10.5, 26.0), lens=24)
render("probe_f7_corridor_west")

set_cam((33.3, 5.2, 26.5), (33.3, 12.2, 25.0), lens=24)
render("probe_f7_rotunda_floor_door")

print("BRNG_R07_ALL_DONE")
