import bpy, os, sys, json, math, hashlib
from mathutils import Vector
from collections import defaultdict

BLEND_PATH = "modular/buildings/beering_hall.blend"
GIS_PATH = "research/second_pass/buildings/beering_hall/sources/purdue_footprint.json"
OUT_DIR = os.path.abspath("audit/beering_hall/second_pass/review_r06")
REND_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(REND_DIR, exist_ok=True)

ORIGIN_X = -201.3499984741211
ORIGIN_Y = -206.14999389648438
LAT0 = 40.4274
LON0 = -86.9137

def lonlat_to_local(lon, lat):
    wx = (lon - LON0) * 111412.84 * math.cos(math.radians(LAT0))
    wy = (lat - LAT0) * 111040.0
    return (wx - ORIGIN_X, wy - ORIGIN_Y)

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
mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
total_verts = 0
total_faces = 0
obj_info = []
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
        rec["bmin"] = [round(x, 3) for x in omn]
        rec["bmax"] = [round(x, 3) for x in omx]
        total_verts += len(me.vertices)
        total_faces += len(me.polygons)
        mat_names = [m.name if m else "NONE" for m in o.data.materials]
        is_ext = "ext" in o.name.lower()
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
                "obj": o.name, "is_ext": is_ext, "mat": mname, "n": n, "d": d,
                "bbox2": (min(us), max(us), min(vs), max(vs)), "area": poly.area, "center": center
            })
            if ("glass" in mname.lower() or "glaz" in mname.lower()) and "spandrel" not in mname.lower() and is_ext:
                glass_faces.append({"obj": o.name, "mat": mname, "n": n, "center": center, "area": poly.area})
        oe.to_mesh_clear()
    obj_info.append(rec)

# GIS footprint comparison
gis = json.load(open(GIS_PATH))
rings = gis["features"][0]["geometry"]["rings"][0]
gis_pts = [lonlat_to_local(lon, lat) for lon, lat in rings]
gis_dists = [round(min(math.hypot(gx - wx, gy - wy) for wx, wy in wall_pts_2d), 3) for gx, gy in gis_pts] if wall_pts_2d else []

# Same-facing coplanar z-fighting detector (different materials)
zf_pairs = defaultdict(int)
zf_ext = 0
zf_int = 0
zf_samples = []
for key, recs in plane_buckets.items():
    if len(recs) < 2 or len(recs) > 1000: continue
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
                if a["is_ext"] or b["is_ext"]: zf_ext += 1
                else: zf_int += 1
                if len(zf_samples) < 30:
                    zf_samples.append({
                        "pair": pair, "objs": [a["obj"], b["obj"]],
                        "dist_mm": round(abs(a["d"] - b["d"]) * 1000, 3),
                        "area_m2": round(ox * oy, 3),
                        "center": [round(x, 2) for x in a["center"]]
                    })

# Exterior glass raycast blockage check (check both inward & outward up to 0.35m for solid opaque wall)
blocked = []
for gf in glass_faces:
    if gf["area"] < 0.15: continue
    for sign in (1.0, -1.0):
        origin = gf["center"] + gf["n"] * (0.04 * sign)
        direction = gf["n"] * sign
        hit, loc, norm, idx, hit_obj, _ = sc.ray_cast(dg, origin, direction, distance=0.25)
        if hit and hit_obj and hit_obj.type == 'MESH':
            hm = hit_obj.data.materials[hit_obj.data.polygons[idx].material_index].name if (idx < len(hit_obj.data.polygons) and hit_obj.data.polygons[idx].material_index < len(hit_obj.data.materials) and hit_obj.data.materials[hit_obj.data.polygons[idx].material_index]) else "NONE"
            if not any(k in hm.lower() for k in ("glass", "glaz", "mullion", "frame", "bronze", "aluminum", "metal")):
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
    "same_facing_zfighting_ext": zf_ext,
    "same_facing_zfighting_int": zf_int,
    "same_facing_zfighting_pairs": dict(sorted(zf_pairs.items(), key=lambda kv: -kv[1])),
    "zfighting_samples": zf_samples,
    "ext_glass_checked": len(glass_faces),
    "blocked_ext_glass_count": len(blocked),
    "blocked_ext_glass_samples": blocked[:20],
    "objects": obj_info
}

with open(os.path.join(OUT_DIR, "geometry_audit.json"), "w") as f:
    json.dump(audit, f, indent=2)
print("BRNG_R06_AUDIT_DONE SHA256:", digest)
print("SCENE_OBJS:", len(all_objs), "COL_OBJS:", len(col_objs), "ZF_TOTAL:", audit["same_facing_zfighting_total"], "ZF_EXT:", zf_ext, "ZF_INT:", zf_int, "BLOCKED_GLASS:", len(blocked))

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
sc.view_settings.exposure = -0.30

w = bpy.data.worlds.new('V2_World')
w.use_nodes = True
nt = w.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value = (0.64, 0.74, 0.87, 1.0)
bg.inputs[1].default_value = 0.70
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

def set_cam(loc, target, lens=35, ortho=None, clip_start=0.1):
    for o in list(sc.objects):
        if o.name.startswith('V2_Cam'):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new('V2_Cam')
    cd.lens = lens; cd.clip_start = clip_start; cd.clip_end = 2000
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    c = bpy.data.objects.new('V2_Cam', cd)
    sc.collection.objects.link(c)
    c.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = c
    return c

def render(name):
    fp = os.path.join(REND_DIR, name + ".png")
    sc.render.filepath = fp
    bpy.ops.render.render(write_still=True)
    print("BRNG_R06_RENDERED:", name)

# EXTERIOR (8 views)
set_cam((0.5, 4.0, 140.0), (0.5, 4.0, 0.0), ortho=96.0)
render("ext_roof_full")

set_cam((62.0, -14.0, 29.0), (31.0, 12.0, 21.0), lens=42)
render("ext_closeup_rotunda_east")

set_cam((-46.0, -16.0, 28.0), (-17.0, 13.0, 25.0), lens=50)
render("ext_closeup_tower_sw")

set_cam((10.0, -12.0, 32.0), (-13.0, 14.0, 28.0), lens=45)
render("ext_closeup_penthouse_east")

set_cam((-22.0, -54.0, 3.2), (-22.0, -34.0, 3.2), lens=42)
render("ext_closeup_south_portal")

set_cam((-56.0, -56.0, 16.0), (-22.0, -24.0, 6.5), lens=38)
render("ext_closeup_sw_wing")

set_cam((26.0, -24.0, 11.0), (4.0, -4.0, 5.5), lens=35)
render("ext_closeup_courtyard_connector")

set_cam((68.0, 72.0, 34.0), (5.0, 16.0, 13.0), lens=32)
render("ext_ne_oblique")

# INTERIOR CUTAWAY PLANS (F1, F2, F7)
floor_objs = {
    1: "BRNG_Int_Floor1", 2: "BRNG_Int_Floor2", 3: "BRNG_Int_Floor3",
    4: "BRNG_Int_Floor4", 5: "BRNG_Int_Floor5", 6: "BRNG_Int_Floor6",
    7: "BRNG_Int_Floor7_Vision21",
}
cut_z = {1: 2.8, 2: 6.9, 7: 27.6}
cam_z = 80.0
sc.render.resolution_x = 760
sc.render.resolution_y = 760
sc.view_settings.exposure = -0.1
for fl in [1, 2, 7]:
    hidden = []
    for o in col_objs:
        hide = False
        if o.name in ("BRNG_Ext_WestRoof",) and fl <= 3: hide = True
        if o.name in ("BRNG_Ext_Penthouse7",) and fl <= 6: hide = True
        for fnum, fname in floor_objs.items():
            if o.name == fname and fnum > fl: hide = True
        if o.name == "BRNG_Int_BRNG2280_Auditorium" and fl != 2: hide = True
        if hide:
            o.hide_render = True; hidden.append(o)
    cx, cy, osc = (0.5, 4.0, 82.0) if fl <= 2 else (6.0, 13.5, 70.0)
    set_cam((cx, cy, cam_z), (cx, cy, 0.0), ortho=osc, clip_start=cam_z - cut_z[fl])
    render(f"plan_f{fl}_cutaway")
    for o in hidden: o.hide_render = False

# INTERIOR EYE-LEVEL NATIVE-LIGHTING PROBES (ZERO ADDED LIGHTS!)
sc.render.resolution_x = 760
sc.render.resolution_y = 480
sc.cycles.samples = 16
sc.cycles.max_bounces = 5
sc.view_settings.exposure = 0.0

# 1. Main Lobby (3D gold lettering, oak desk, slim LCD monitors)
set_cam((3.0, -0.5, 1.65), (-8.0, -0.5, 1.65), lens=26)
render("probe_native_lobby")

# 2. BRNG 2290 Tiered Lecture Room (Floor 2 East of corridor)
set_cam((-12.5, -16.0, 6.2), (-20.0, -16.0, 5.2), lens=24)
render("probe_f2_brng2290")

# 3. BRNG 2280 Auditorium backwall & curved tiers
set_cam((-4.0, -22.0, 5.8), (2.0, -6.0, 6.2), lens=24)
render("probe_f2_brng2280_backwall")

# 4. Vision 21 Rotunda (spotless floor, 12 executive chairs, chandelier)
set_cam((33.3, 5.2, 26.5), (33.3, 12.2, 25.0), lens=24)
render("probe_f7_rotunda_floor_door")

# 5. Floor 7 Executive Corridor looking West into hollowed Central Tower
set_cam((12.0, 10.5, 26.2), (-16.0, 10.5, 26.0), lens=24)
render("probe_f7_corridor_west")

# 6. Enclosed Central Stairwell (Floor 1 -> Floor 2)
set_cam((-12.0, 19.5, 2.2), (-12.0, 14.5, 3.2), lens=22)
render("probe_central_stairwell")

# 7. Floor 4 Office Bar Curved SE Suite (extended floor/ceiling, white plaster reveals, inward doors)
set_cam((24.0, 10.5, 13.9), (34.0, 10.5, 13.7), lens=24)
render("probe_f4_se_curved_suite")

# 8. Floor 1 West Classroom SW corner (3x2 troffers, white plaster window reveals)
set_cam((-26.0, -28.0, 1.6), (-35.0, -32.0, 1.4), lens=24)
render("probe_native_classroom_sw")

print("BRNG_R06_ALL_INDEPENDENT_RENDERS_DONE")
