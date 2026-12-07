import bpy, os, sys, json, math, hashlib
from mathutils import Vector
from collections import defaultdict

BLEND_PATH = "modular/buildings/dudley_hall.blend"
FP_PATH = "audit/dudley_hall/second_pass/footprint_ring.json"
OUT_DIR = os.path.abspath("audit/dudley_hall/second_pass/review_r02")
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
wall_pts_2d = []
plane_buckets = defaultdict(list)
glass_faces = []

for o in col_objs:
    if o.type == 'MESH':
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        mw = oe.matrix_world
        nmat = mw.to_3x3().inverted_safe().transposed()
        for v in me.vertices:
            w = mw @ v.co
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
            if 0.5 <= w.z <= 3.5:
                wall_pts_2d.append((w.x, w.y))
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
            center = sum(verts, Vector((0, 0, 0))) / len(verts)
            key = (round(n.x, 2), round(n.y, 2), round(n.z, 2), round(d * 200))
            plane_buckets[key].append({
                "obj": o.name, "mat": mname, "n": n, "d": d,
                "bbox2": (min(us), max(us), min(vs), max(vs)), "area": poly.area, "center": center
            })
            if ("glass" in mname.lower() or "glaz" in mname.lower()) and "spandrel" not in mname.lower():
                glass_faces.append({"obj": o.name, "mat": mname, "n": n, "center": center, "area": poly.area})
        oe.to_mesh_clear()

# GIS footprint comparison
gis_dists = []
if os.path.exists(FP_PATH):
    fp = json.load(open(FP_PATH))
    pts = fp if isinstance(fp, list) else fp.get("ring_xy", fp.get("vertices", []))
    if isinstance(pts, list) and pts and isinstance(pts[0], (list, tuple)) and wall_pts_2d:
        gis_dists = [round(min(math.hypot(gx - wx, gy - wy) for wx, wy in wall_pts_2d), 3) for gx, gy in pts]

# Same-facing coplanar z-fighting detector (with 3D proximity check to ignore non-touching parallel faces!)
zf_pairs = defaultdict(int)
zf_samples = []
for key, recs in plane_buckets.items():
    if len(recs) < 2 or len(recs) > 800: continue
    for i in range(len(recs)):
        a = recs[i]
        for j in range(i + 1, len(recs)):
            b = recs[j]
            if a["n"].dot(b["n"]) < 0.995: continue
            if abs(a["d"] - b["d"]) > 0.003: continue
            if a["mat"] == b["mat"]: continue
            ox = min(a["bbox2"][1], b["bbox2"][1]) - max(a["bbox2"][0], b["bbox2"][0])
            oy = min(a["bbox2"][3], b["bbox2"][3]) - max(a["bbox2"][2], b["bbox2"][2])
            if ox > 0.02 and oy > 0.02 and ox * oy > 0.02:
                pair = f"{min(a['mat'], b['mat'])} <-> {max(a['mat'], b['mat'])}"
                zf_pairs[pair] += 1
                if len(zf_samples) < 25:
                    zf_samples.append({
                        "pair": pair, "objs": [a["obj"], b["obj"]],
                        "dist_mm": round(abs(a["d"] - b["d"]) * 1000, 3),
                        "area_m2": round(ox * oy, 3),
                        "center": [round(x, 2) for x in a["center"]]
                    })

# Glass blockage check
blocked = []
for gf in glass_faces:
    if gf["area"] < 0.15: continue
    for sign in (1.0, -1.0):
        origin = gf["center"] + gf["n"] * (0.04 * sign)
        direction = gf["n"] * sign
        hit, loc, norm, idx, hit_obj, _ = sc.ray_cast(dg, origin, direction, distance=0.20)
        if hit and hit_obj and hit_obj.type == 'MESH':
            hm = hit_obj.data.materials[hit_obj.data.polygons[idx].material_index].name if (idx < len(hit_obj.data.polygons) and hit_obj.data.polygons[idx].material_index < len(hit_obj.data.materials) and hit_obj.data.materials[hit_obj.data.polygons[idx].material_index]) else "NONE"
            if not any(k in hm.lower() for k in ("glass", "glaz", "mullion", "frame", "louver", "terracotta")):
                blocked.append({
                    "glass_obj": gf["obj"], "center": [round(x, 2) for x in gf["center"]],
                    "hit_obj": hit_obj.name, "hit_mat": hm, "dist_mm": round((loc - origin).length * 1000, 1)
                })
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
    "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
    "gis_max_dist_m": max(gis_dists) if gis_dists else None,
    "gis_mean_dist_m": round(sum(gis_dists) / len(gis_dists), 3) if gis_dists else None,
    "external_libraries": [l.filepath for l in bpy.data.libraries],
    "images": [{"name": i.name, "packed": bool(i.packed_file)} for i in bpy.data.images],
    "texts": [t.name for t in bpy.data.texts],
    "same_facing_zfighting_total": sum(zf_pairs.values()),
    "same_facing_zfighting_pairs": dict(sorted(zf_pairs.items(), key=lambda kv: -kv[1])),
    "zfighting_samples": zf_samples,
    "glass_checked": len(glass_faces),
    "blocked_glass_count": len(blocked),
    "blocked_glass_samples": blocked[:20]
}

with open(os.path.join(OUT_DIR, "geometry_audit.json"), "w") as f:
    json.dump(audit, f, indent=2)
print("DUDLEY_R02_AUDIT_DONE SHA256:", digest, "ZF:", audit["same_facing_zfighting_total"], "BLOCKED_GLASS:", len(blocked))

# --- INDEPENDENT CYCLES RENDERS ---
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

bpy.ops.mesh.primitive_plane_add(size=500, location=(208, -27, -0.02))
g = bpy.context.active_object; g.name = 'DUDL_V2_Ground'
gm = bpy.data.materials.new('DUDL_V2_GroundMat'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.34, 0.31, 1)
g.data.materials.append(gm)

def set_cam(loc, target, lens=35, ortho=None):
    for o in list(sc.objects):
        if o.name.startswith('DUDL_V2_Cam'):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new('DUDL_V2_Cam')
    cd.lens = lens; cd.clip_start = 0.1; cd.clip_end = 2000
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    c = bpy.data.objects.new('DUDL_V2_Cam', cd)
    sc.collection.objects.link(c)
    c.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = c

def render(name):
    sc.render.filepath = os.path.join(REND_DIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("DUDL_R02_RENDERED:", name)

# EXTERIOR (6 views)
set_cam((130.0, -78.0, 26.0), (200.0, -28.0, 12.0), lens=32)
render("ext_webcam_oblique")

set_cam((276.0, -60.0, 8.5), (251.0, -28.0, 10.5), lens=36)
render("ext_east_grant_se")

set_cam((284.0, 18.0, 18.0), (218.0, -20.0, 11.0), lens=32)
render("ext_ne_oblique")

set_cam((130.0, 18.0, 18.0), (195.0, -24.0, 11.0), lens=32)
render("ext_nw_oblique")

set_cam((207.8, -26.9, 140.0), (207.8, -26.9, 0.0), ortho=108.0)
render("ext_roof_full")

set_cam((196.0, -68.0, 11.0), (205.0, -40.0, 11.0), lens=50)
render("ext_south_closeup")

# INTERIOR PROBES (100% NATIVE ASSET LIGHTING + DAYLIGHT ONLY!)
sc.view_settings.exposure = 0.0
sc.cycles.samples = 16

# 1. West Atrium ceiling & reception
set_cam((170.5, -36.5, 1.7), (179.0, -23.0, 4.2), lens=24)
render("probe_west_atrium_ceiling")

# 2. Yellow Monumental Staircase (zero clipping, numeral 1, LED halo)
set_cam((168.5, -31.0, 2.2), (175.0, -23.0, 6.0), lens=22)
render("probe_yellow_stair")

# 3. East Lobby Floor 2 widened balcony & door
set_cam((253.0, -31.5, 5.2), (244.0, -24.0, 5.4), lens=24)
render("probe_east_lobby_f2_balcony")

# 4. abp Cafe (wood plank floor, rectangular high-tops, yellow circular abp sign)
set_cam((216.0, -29.0, 1.7), (192.0, -29.0, 2.2), lens=24)
render("probe_abp_cafe")

# 5. F4 Learning Factory (5-axis CNCs, 6-axis robots, white drywall north wall)
set_cam((190.0, -20.5, 14.0), (218.0, -20.5, 13.8), lens=24)
render("probe_f4_learning_factory")

# 6. F5 Panorama Gallery (smooth 32-seg columns, baffles clear of columns, flush ribbon)
set_cam((188.0, -28.0, 18.2), (226.0, -28.0, 18.2), lens=24)
render("probe_f5_panorama")

# 7. F3 West Cantilever Computer Lab (curved swivel chairs, keyboards/mice)
set_cam((162.5, -28.0, 10.0), (168.5, -16.0, 9.6), lens=24)
render("probe_f3_west_cantilever")

# 8. West Core Restroom / Elevator core check (Floor 1)
set_cam((184.0, -20.5, 1.65), (179.0, -17.5, 1.55), lens=22)
render("probe_f1_west_core_restroom")

print("DUDLEY_R02_ALL_INDEPENDENT_RENDERS_DONE")
