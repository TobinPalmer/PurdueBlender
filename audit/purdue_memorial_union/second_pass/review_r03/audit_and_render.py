import bpy, os, sys, json, math, hashlib
from mathutils import Vector
from collections import defaultdict

BLEND_PATH = "modular/buildings/purdue_memorial_union.blend"
GIS_PATH = "research/second_pass/buildings/purdue_memorial_union/sources/purdue_footprint.json"
OUT_DIR = os.path.abspath("audit/purdue_memorial_union/second_pass/review_r03")
REND_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(REND_DIR, exist_ok=True)

ORIGIN_X = 205.75
ORIGIN_Y = -271.6500015258789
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
col = bpy.data.collections.get("Asset_purdue_memorial_union")
all_objs = list(bpy.data.objects)
col_objs = list(col.all_objects) if col else []

dg = bpy.context.evaluated_depsgraph_get()
mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
total_verts = 0
total_faces = 0
wall_pts_2d = []
plane_buckets = defaultdict(list)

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
        oe.to_mesh_clear()

# GIS footprint comparison
gis = json.load(open(GIS_PATH))
rings = gis["features"][0]["geometry"]["rings"][0]
gis_pts = [lonlat_to_local(lon, lat) for lon, lat in rings]
gis_dists = [round(min(math.hypot(gx - wx, gy - wy) for wx, wy in wall_pts_2d), 3) for gx, gy in gis_pts] if wall_pts_2d else []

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
    "zfighting_samples": zf_samples
}

with open(os.path.join(OUT_DIR, "geometry_audit.json"), "w") as f:
    json.dump(audit, f, indent=2)
print("PMU_R03_AUDIT_DONE SHA256:", digest, "ZF:", audit["same_facing_zfighting_total"], "GIS_MEAN:", audit["gis_mean_dist_m"], "GIS_MAX:", audit["gis_max_dist_m"])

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

w = bpy.data.worlds.new('PMU_V2_World')
w.use_nodes = True
nt = w.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value = (0.62, 0.72, 0.85, 1.0)
bg.inputs[1].default_value = 0.65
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

def set_cam(loc, target, lens=35, ortho=None):
    for o in list(sc.objects):
        if o.name.startswith('PMU_V2_Cam'):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new('PMU_V2_Cam')
    cd.lens = lens; cd.clip_start = 0.1; cd.clip_end = 2000
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    c = bpy.data.objects.new('PMU_V2_Cam', cd)
    sc.collection.objects.link(c)
    c.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = c

def render(name):
    sc.render.filepath = os.path.join(REND_DIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("PMU_R03_RENDERED:", name)

# EXTERIOR (6 views)
set_cam((10.0, 8.0, 160.0), (10.0, 8.0, 0.0), ortho=132.0)
render("ext_roof_full")

set_cam((14.15, -72.0, 8.5), (14.15, -42.0, 10.5), lens=38)
render("ext_south_tower_closeup")

set_cam((34.0, -68.0, 6.0), (34.0, -34.0, 6.5), lens=34)
render("ext_east_terrace_closeup")

set_cam((-54.0, -76.0, 9.0), (-12.0, -38.0, 7.5), lens=32)
render("ext_sw_oblique_closeup")

set_cam((68.0, 26.0, 26.0), (18.0, 2.0, 6.0), lens=32)
render("ext_east_courtyard_oblique")

set_cam((-78.0, 78.0, 24.0), (-14.0, 24.0, 7.5), lens=32)
render("ext_nw_oblique")

# INTERIOR PROBES (100% NATIVE LIGHTS + DAYLIGHT ONLY!)
sc.view_settings.exposure = 0.0
sc.cycles.samples = 16

set_cam((12.0, -39.0, 5.8), (18.5, -24.0, 7.2), lens=26)
render("probe_great_hall_ne_gap")

set_cam((14.15, -18.5, 9.5), (14.15, -34.0, 7.5), lens=24)
render("probe_grand_stair_mezzanine")

set_cam((4.0, -34.0, 5.4), (-10.0, -39.0, 5.5), lens=24)
render("probe_east_main_lounge")

set_cam((6.0, -14.0, 1.65), (18.0, -8.0, 1.6), lens=24)
render("probe_ground_fireside_market")

set_cam((-20.0, -24.0, 1.65), (-35.0, -24.0, 1.6), lens=24)
render("probe_ground_hail_purdue")

set_cam((-16.0, 51.0, 5.6), (16.0, 51.0, 6.2), lens=24)
render("probe_north_ballroom")

set_cam((44.0, -36.0, 5.4), (56.0, -24.0, 5.5), lens=24)
render("probe_8eleven_boiler_bar")

set_cam((26.0, -34.0, 9.7), (38.0, -24.0, 9.7), lens=24)
render("probe_f2_degas_corridor")

set_cam((14.15, -29.5, 14.5), (14.15, -41.5, 15.0), lens=24)
render("probe_f3_tower_room320")

set_cam((-32.0, 38.0, 1.65), (-32.0, 15.0, 1.6), lens=24)
render("probe_ground_nw_rooms")

print("PMU_R03_ALL_INDEPENDENT_RENDERS_DONE")
