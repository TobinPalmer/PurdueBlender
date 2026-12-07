import bpy, os, json, math, hashlib
from mathutils import Vector
from collections import defaultdict

BLEND_PATH = "modular/buildings/purdue_memorial_union.blend"
OUT_DIR = os.path.abspath("audit/purdue_memorial_union/second_pass/review_r04")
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
col = bpy.data.collections.get("Asset_purdue_memorial_union")
all_objs = list(bpy.data.objects)
col_objs = list(col.all_objects) if col else []

dg = bpy.context.evaluated_depsgraph_get()
mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
total_verts = 0; total_faces = 0
plane_buckets = defaultdict(list)

for o in col_objs:
    if o.type == 'MESH':
        oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = oe.matrix_world
        nmat = mw.to_3x3().inverted_safe().transposed()
        for v in me.vertices:
            w = mw @ v.co
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
        total_verts += len(me.vertices); total_faces += len(me.polygons)
        mat_names = [m.name if m else "NONE" for m in o.data.materials]
        for poly in me.polygons:
            if poly.area < 0.005: continue
            verts = [mw @ me.vertices[vi].co for vi in poly.vertices]
            n = (nmat @ poly.normal).normalized()
            d = n.dot(verts[0])
            mname = mat_names[poly.material_index] if poly.material_index < len(mat_names) else "NONE"
            up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
            u = n.cross(up).normalized(); v = n.cross(u).normalized()
            us = [p.dot(u) for p in verts]; vs = [p.dot(v) for p in verts]
            key = (round(n.x, 2), round(n.y, 2), round(n.z, 2), round(d * 200))
            plane_buckets[key].append({"obj": o.name, "mat": mname, "n": n, "d": d, "bbox2": (min(us), max(us), min(vs), max(vs))})
        oe.to_mesh_clear()

zf_pairs = defaultdict(int)
for key, recs in plane_buckets.items():
    if len(recs) < 2 or len(recs) > 800: continue
    for i in range(len(recs)):
        a = recs[i]
        for j in range(i + 1, len(recs)):
            b = recs[j]
            if a["n"].dot(b["n"]) < 0.995 or abs(a["d"] - b["d"]) > 0.003 or a["mat"] == b["mat"]: continue
            ox = min(a["bbox2"][1], b["bbox2"][1]) - max(a["bbox2"][0], b["bbox2"][0])
            oy = min(a["bbox2"][3], b["bbox2"][3]) - max(a["bbox2"][2], b["bbox2"][2])
            if ox > 0.02 and oy > 0.02 and ox * oy > 0.02:
                zf_pairs[f"{min(a['mat'], b['mat'])} <-> {max(a['mat'], b['mat'])}"] += 1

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
    "same_facing_zfighting_total": sum(zf_pairs.values()),
    "same_facing_zfighting_pairs": dict(sorted(zf_pairs.items(), key=lambda kv: -kv[1]))
}
with open(os.path.join(OUT_DIR, "geometry_audit.json"), "w") as f:
    json.dump(audit, f, indent=2)
print("PMU_R04_AUDIT:", digest, "OBJS:", len(all_objs), len(col_objs), "ZF:", audit["same_facing_zfighting_total"])

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 14
sc.cycles.use_denoising = True
try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.cycles.max_bounces = 4
sc.render.resolution_x = 800
sc.render.resolution_y = 500
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.view_settings.exposure = -0.35

w = bpy.data.worlds.new('PMU_V2_World'); w.use_nodes = True
nt = w.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value = (0.62, 0.72, 0.85, 1.0); bg.inputs[1].default_value = 0.65
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(bg.outputs[0], out.inputs[0])
sc.world = w

sun_d = bpy.data.lights.new('PMU_V2_Sun', 'SUN')
sun_d.energy = 2.6; sun_d.angle = math.radians(2)
sun = bpy.data.objects.new('PMU_V2_Sun', sun_d)
sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(48), 0, math.radians(38))

bpy.ops.mesh.primitive_plane_add(size=500, location=(0, 0, -0.02))
g = bpy.context.active_object; g.name = 'PMU_V2_Ground'
gm = bpy.data.materials.new('PMU_V2_GroundMat'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.34, 0.31, 1)
g.data.materials.append(gm)

def set_cam(loc, target, lens=34, ortho=None):
    for o in list(sc.objects):
        if o.name.startswith('PMU_V2_Cam'): bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new('PMU_V2_Cam'); cd.lens = lens; cd.clip_start = 0.1; cd.clip_end = 2000
    if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
    c = bpy.data.objects.new('PMU_V2_Cam', cd); sc.collection.objects.link(c)
    c.location = Vector(loc)
    c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = c

def render(name):
    sc.render.filepath = os.path.join(REND_DIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("PMU_R04_RENDERED:", name)

# 3 Exterior targeted checks (EXT-R03-1 & EXT-R03-2)
set_cam((10.0, 8.0, 160.0), (10.0, 8.0, 0.0), ortho=132.0)
render("ext_roof_full")

set_cam((68.0, 26.0, 26.0), (18.0, 2.0, 6.0), lens=32)
render("ext_east_courtyard_oblique")

set_cam((34.0, -68.0, 6.0), (34.0, -34.0, 6.5), lens=34)
render("ext_east_terrace_closeup")

# 5 Interior 100%-native targeted checks (INT-R03-1, INT-R03-2, INT-R03-3, Room 320 arch)
sc.view_settings.exposure = 0.0
sc.cycles.samples = 16

set_cam((12.0, -39.0, 5.8), (18.5, -24.0, 7.2), lens=26)
render("probe_great_hall_ne_gap")

set_cam((4.0, -34.0, 5.4), (-10.0, -39.0, 5.5), lens=24)
render("probe_east_main_lounge")

set_cam((6.0, -14.0, 1.65), (18.0, -8.0, 1.6), lens=24)
render("probe_ground_fireside_market")

set_cam((14.15, -29.5, 14.5), (14.15, -41.5, 15.0), lens=24)
render("probe_f3_tower_room320")

# Ground NW corridor (inside open corridor x = -27.5, y = 20 -> 50)
set_cam((-27.5, 22.0, 1.65), (-27.5, 50.0, 1.6), lens=24)
render("probe_ground_nw_corridor")

print("PMU_R04_ALL_DONE")
