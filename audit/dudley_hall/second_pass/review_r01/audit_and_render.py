import bpy, os, sys, json, math, hashlib
from mathutils import Vector
from collections import defaultdict

BLEND_PATH = "modular/buildings/dudley_hall.blend"
FP_PATH = "audit/dudley_hall/second_pass/footprint_ring.json"
OUT_DIR = os.path.abspath("audit/dudley_hall/second_pass/review_r01")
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
col = bpy.data.collections.get("Asset_dudley_hall")
all_objs = list(bpy.data.objects)
col_objs = list(col.all_objects) if col else []

dg = bpy.context.evaluated_depsgraph_get()
mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
total_verts = 0
total_faces = 0
obj_summary = []
wall_pts_2d = []
plane_buckets = defaultdict(list)
glass_faces = []

for o in col_objs:
    rec = {"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None}
    if o.type == 'MESH':
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        mw = oe.matrix_world
        nmat = mw.to_3x3().inverted_safe().transposed()
        omn = Vector((1e9, 1e9, 1e9)); omx = Vector((-1e9, -1e9, -1e9))
        for v in me.vertices:
            w = mw @ v.co
            omn = Vector(map(min, omn, w)); omx = Vector(map(max, omx, w))
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
            if 0.5 <= w.z <= 4.0:
                wall_pts_2d.append((w.x, w.y))
        rec["verts"] = len(me.vertices)
        rec["faces"] = len(me.polygons)
        rec["bmin"] = [round(x, 2) for x in omn]
        rec["bmax"] = [round(x, 2) for x in omx]
        total_verts += len(me.vertices)
        total_faces += len(me.polygons)
        mat_names = [m.name if m else "NONE" for m in o.data.materials]
        for poly in me.polygons:
            if poly.area < 0.005: continue
            verts = [mw @ me.vertices[vi].co for vi in poly.vertices]
            n = (nmat @ poly.normal).normalized()
            d = n.dot(verts[0])
            mname = mat_names[poly.material_index] if poly.material_index < len(mat_names) else "NONE"
            up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
            u = n.cross(up).normalized()
            v = n.cross(u).normalized()
            us = [p.dot(u) for p in verts]
            vs = [p.dot(v) for p in verts]
            center = sum(verts, Vector((0,0,0))) / len(verts)
            key = (round(n.x, 2), round(n.y, 2), round(n.z, 2), round(d * 200))
            plane_buckets[key].append({
                "obj": o.name, "mat": mname, "n": n, "d": d,
                "bbox2": (min(us), max(us), min(vs), max(vs)), "area": poly.area, "center": center
            })
            if "glass" in mname.lower() or "glaz" in mname.lower():
                glass_faces.append({"obj": o.name, "mat": mname, "n": n, "center": center, "area": poly.area})
        oe.to_mesh_clear()
    elif o.type == 'LIGHT':
        rec["light_type"] = o.data.type
        rec["energy"] = round(o.data.energy, 2)
        rec["loc"] = [round(x, 2) for x in o.location]
    obj_summary.append(rec)

# GIS footprint comparison
gis_dists = []
gis_x = []; gis_y = []
if os.path.exists(FP_PATH):
    fp = json.load(open(FP_PATH))
    pts = fp if isinstance(fp, list) else fp.get("ring_xy", fp.get("vertices", []))
    if isinstance(pts, list) and pts and isinstance(pts[0], (list, tuple)):
        gis_x = [p[0] for p in pts]; gis_y = [p[1] for p in pts]
        if wall_pts_2d:
            gis_dists = [round(min(math.hypot(gx-wx, gy-wy) for wx, wy in wall_pts_2d), 3) for gx, gy in pts]

# Same-facing coplanar z-fighting detector
zf_pairs = defaultdict(int)
zf_samples = []
for key, recs in plane_buckets.items():
    if len(recs) < 2 or len(recs) > 800: continue
    for i in range(len(recs)):
        a = recs[i]
        for j in range(i+1, len(recs)):
            b = recs[j]
            if a["n"].dot(b["n"]) < 0.995: continue
            if abs(a["d"] - b["d"]) > 0.003: continue
            if a["mat"] == b["mat"]: continue
            ox = min(a["bbox2"][1], b["bbox2"][1]) - max(a["bbox2"][0], b["bbox2"][0])
            oy = min(a["bbox2"][3], b["bbox2"][3]) - max(a["bbox2"][2], b["bbox2"][2])
            if ox > 0.02 and oy > 0.02 and ox * oy > 0.02:
                pair = f"{min(a['mat'], b['mat'])} <-> {max(a['mat'], b['mat'])}"
                zf_pairs[pair] += 1
                if len(zf_samples) < 30:
                    zf_samples.append({
                        "pair": pair, "objs": [a["obj"], b["obj"]],
                        "dist_mm": round(abs(a["d"] - b["d"])*1000, 3),
                        "area_m2": round(ox*oy, 3),
                        "center": [round(x, 2) for x in a["center"]]
                    })

# Blocked glass check
blocked_glass = []
for gf in glass_faces:
    if gf["area"] < 0.15: continue
    c = gf["center"]; n = gf["n"]
    for sign in (1.0, -1.0):
        hit, loc, norm, idx, obj, mat = sc.ray_cast(dg, c + n * (0.004 * sign), n * sign, distance=0.06)
        if hit and obj and obj.type == 'MESH':
            mnames = [m.name if m else "NONE" for m in obj.data.materials]
            hm = mnames[obj.data.polygons[idx].material_index] if idx < len(obj.data.polygons) and obj.data.polygons[idx].material_index < len(mnames) else "NONE"
            if not any(k in hm.lower() for k in ["glass", "glaz", "mullion", "frame", "metal", "zinc", "charcoal"]):
                blocked_glass.append({
                    "glass_obj": gf["obj"], "center": [round(x, 2) for x in c],
                    "hit_obj": obj.name, "hit_mat": hm, "dist_mm": round((loc - c).length * 1000, 1)
                })
                break

libs = [l.filepath for l in bpy.data.libraries]
imgs = [{"name": i.name, "filepath": i.filepath, "packed": bool(i.packed_file)} for i in bpy.data.images]
texts = [{"name": t.name, "use_module": t.use_module} for t in bpy.data.texts]

report = {
    "asset_path": BLEND_PATH,
    "asset_sha256": digest,
    "scene_name": sc.name,
    "collection_name": col.name if col else None,
    "objects_in_collection": len(col_objs),
    "objects_outside_collection": [o.name for o in all_objs if o not in col_objs],
    "cameras_in_asset": [o.name for o in col_objs if o.type == 'CAMERA'],
    "lights_in_asset": [o.name for o in col_objs if o.type == 'LIGHT'],
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x, 4) for x in mn],
    "bounds_max": [round(x, 4) for x in mx],
    "size_m": [round(x, 4) for x in (mx - mn)],
    "gis_x": [round(min(gis_x), 3), round(max(gis_x), 3)] if gis_x else None,
    "gis_y": [round(min(gis_y), 3), round(max(gis_y), 3)] if gis_y else None,
    "gis_max_dist_m": max(gis_dists) if gis_dists else None,
    "gis_mean_dist_m": round(sum(gis_dists)/len(gis_dists), 3) if gis_dists else None,
    "external_libraries": libs,
    "images": imgs,
    "texts": texts,
    "same_facing_zfighting_total": sum(zf_pairs.values()),
    "same_facing_zfighting_pairs": dict(sorted(zf_pairs.items(), key=lambda x: -x[1])),
    "zfighting_samples": zf_samples,
    "glass_checked": sum(1 for g in glass_faces if g["area"] >= 0.15),
    "blocked_glass_count": len(blocked_glass),
    "blocked_glass_samples": blocked_glass[:20],
    "objects": obj_summary,
}
with open(os.path.join(OUT_DIR, "geometry_audit.json"), "w") as f:
    json.dump(report, f, indent=2)
print("DUDLEY_AUDIT_DONE SHA256:", digest)
print("BOUNDS:", report["bounds_min"], "to", report["bounds_max"], "size:", report["size_m"])
print("ZF_TOTAL:", report["same_facing_zfighting_total"], "PAIRS:", json.dumps(report["same_facing_zfighting_pairs"], indent=2))
print("BLOCKED_GLASS:", report["blocked_glass_count"], "/", report["glass_checked"])

# --- INDEPENDENT VERIFICATION RENDERS ---
for o in list(sc.objects):
    if o not in col_objs:
        bpy.data.objects.remove(o, do_unlink=True)

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 14
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
sc.cycles.max_bounces = 5
sc.render.resolution_x = 800
sc.render.resolution_y = 500
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.view_settings.exposure = -0.35

w = bpy.data.worlds.new('DUDL_V2_World')
w.use_nodes = True
nt = w.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value = (0.62, 0.72, 0.85, 1.0)
bg.inputs[1].default_value = 0.65
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(bg.outputs[0], out.inputs[0])
sc.world = w

sun_d = bpy.data.lights.new('DUDL_V2_Sun', 'SUN')
sun_d.energy = 2.6; sun_d.angle = math.radians(2)
sun = bpy.data.objects.new('DUDL_V2_Sun', sun_d)
sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(48), 0, math.radians(38))

cx, cy = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2
bpy.ops.mesh.primitive_plane_add(size=450, location=(cx, cy, -0.02))
g = bpy.context.active_object; g.name = 'DUDL_V2_Ground'
gm = bpy.data.materials.new('DUDL_V2_GroundMat'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.34, 0.31, 1)
g.data.materials.append(gm)

def set_cam(loc, target, lens=35, ortho=None, clip_start=0.1):
    for o in list(sc.objects):
        if o.name.startswith('DUDL_V2_Cam'):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new('DUDL_V2_Cam')
    cd.lens = lens; cd.clip_start = clip_start; cd.clip_end = 2000
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    c = bpy.data.objects.new('DUDL_V2_Cam', cd)
    sc.collection.objects.link(c)
    c.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = c
    return c

def render(name):
    sc.render.filepath = os.path.join(REND_DIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("DUDL_RENDERED:", name)

# Exterior independent views (campus world coords: X in [159, 256.5], Y in [-43, -10.8], Z in [0, 26.25])
# 1. SW Hero matching bsa_N307
set_cam((132.0, -68.0, 2.5), (195.0, -34.0, 12.0), lens=26)
render("ext_sw_hero")

# 2. Webcam elevated oblique matching purdue_webcam_south_2023_06_19
set_cam((120.0, -82.0, 24.0), (205.0, -28.0, 11.0), lens=32)
render("ext_webcam_oblique")

# 3. South sawtooth closeup matching bsa_N313
set_cam((195.0, -68.0, 4.5), (195.0, -40.0, 11.5), lens=38)
render("ext_south_closeup")

# 4. East Grant Street SE corner & lobby closeup
set_cam((280.0, -62.0, 4.0), (252.0, -34.0, 9.0), lens=34)
render("ext_east_grant_se")

# 5. NE Oblique (North brick facade, loading dock, rooftop plant, East pavilion)
set_cam((288.0, 32.0, 22.0), (212.0, -22.0, 10.0), lens=32)
render("ext_ne_oblique")

# 6. NW Oblique (Lambertus hinge joint, West cantilever rear, North stair)
set_cam((128.0, 28.0, 18.0), (178.0, -20.0, 10.0), lens=32)
render("ext_nw_oblique")

# 7. Uncropped roof plan
set_cam((cx, cy, 140.0), (cx, cy, 0.0), ortho=112.0)
render("ext_roof_full")

# Interior independent probes (using ONLY asset's native lights & daylight!)
sc.view_settings.exposure = 0.0
sc.cycles.samples = 16

# 8. West Atrium ceiling void check (looking up-east at fluted oak core + yellow stair + ceiling)
set_cam((168.0, -35.0, 1.7), (176.0, -24.0, 4.5), lens=22)
render("probe_west_atrium_ceiling")

# 9. Yellow Staircase clipping & landing check (Floor 1 -> Floor 2)
set_cam((175.0, -34.0, 3.2), (172.0, -26.5, 4.2), lens=24)
render("probe_yellow_stair_clip")

# 10. East Lobby Floor 2 door-to-guardrail check
set_cam((246.0, -34.0, 3.0), (252.0, -25.0, 5.2), lens=24)
render("probe_east_lobby_f2_door")

# 11. High-Bay Construction Lab from Floor 2 Green Catwalk looking West toward abp cafe
set_cam((216.0, -14.0, 5.8), (192.0, -24.0, 3.5), lens=24)
render("probe_highbay_catwalk")

# 12. Floor 3 Teal Lounge + South Sawtooth Windows
set_cam((194.0, -33.0, 10.1), (222.0, -36.0, 10.0), lens=24)
render("probe_f3_teal_lounge")

# 13. Floor 4 Smart Learning Factory & North Brick Wall
set_cam((192.0, -19.5, 14.3), (220.0, -17.0, 14.0), lens=24)
render("probe_f4_learning_factory")

# 14. Floor 5 Setback Panorama Gallery & Baffles
set_cam((186.0, -31.5, 18.5), (225.0, -31.5, 18.5), lens=24)
render("probe_f5_panorama")

# 15. Floor 3 West Cantilever Box Studio (checking interior visibility through west glass)
set_cam((163.5, -14.0, 10.1), (163.5, -28.0, 9.8), lens=24)
render("probe_f3_west_cantilever")

print("DUDL_ALL_INDEPENDENT_RENDERS_DONE")
