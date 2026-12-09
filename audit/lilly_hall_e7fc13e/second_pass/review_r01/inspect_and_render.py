import bpy, os, json, math, hashlib
from collections import defaultdict, Counter
from mathutils import Vector

BID = "massing_lilly_hall_e7fc13e"
ASSET = f"modular/buildings/{BID}.blend"
COL_NAME = f"Asset_{BID}"
ROOT_NAME = f"AssetRoot_{BID}"
REV_DIR = os.path.abspath(f"audit/{BID}/second_pass/review_r01")
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

OX = -357.141400
OY = -408.165400
THETA = math.radians(-0.596584)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

def uvz(u, v, z):
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))

# 1. SHA-256
h = hashlib.sha256()
with open(ASSET, "rb") as f:
    for ch in iter(lambda: f.read(1 << 20), b""):
        h.update(ch)
digest = h.hexdigest()

# 2. Reopen saved asset
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
sc = bpy.context.scene
col = bpy.data.collections.get(COL_NAME)
objs = list(col.all_objects) if col else []
stray = [o.name for o in bpy.data.objects if o not in objs]
root = bpy.data.objects.get(ROOT_NAME)

dg = bpy.context.evaluated_depsgraph_get()
mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
mesh_cnt = 0
total_verts = 0
total_faces = 0
light_cnt = 0
bad_lights = []
cams = []
missing_mat = []
mats_used = set()

for o in objs:
    if o.type == 'MESH':
        mesh_cnt += 1
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        if not o.data.materials:
            missing_mat.append(o.name)
        for m in o.data.materials:
            if m:
                mats_used.add(m.name)
        oe = o.evaluated_get(dg)
        for c in oe.bound_box:
            wc = oe.matrix_world @ Vector(c)
            mn = Vector((min(mn.x, wc.x), min(mn.y, wc.y), min(mn.z, wc.z)))
            mx = Vector((max(mx.x, wc.x), max(mx.y, wc.y), max(mx.z, wc.z)))
    elif o.type == 'LIGHT':
        light_cnt += 1
        if o.visible_camera or o.visible_glossy or o.visible_transmission:
            bad_lights.append(o.name)
    elif o.type == 'CAMERA':
        cams.append(o.name)

packed = sorted([i.name for i in bpy.data.images if i.packed_file])
unpacked = [i.filepath for i in bpy.data.images if not i.packed_file and i.filepath]
ext_libs = [l.filepath for l in bpy.data.libraries]
ext_fonts = [f.filepath for f in bpy.data.fonts if f.filepath and f.filepath != "<builtin>" and not f.packed_file]

manifest = json.load(open("modular/manifest.json"))
m_entry = [x for x in manifest["assets"] if x["id"] == BID][0]

# Independent True-2D SAT Coplanar Overlap Check (area >= 0.01 m2)
def poly2d_overlap(verts_a, verts_b, n):
    e = verts_a[1] - verts_a[0]
    if e.length < 1e-6:
        return False
    t1 = e.normalized()
    t2 = n.cross(t1).normalized()
    pa = [(v.dot(t1), v.dot(t2)) for v in verts_a]
    pb = [(v.dot(t1), v.dot(t2)) for v in verts_b]
    for poly in (pa, pb):
        m = len(poly)
        for k in range(m):
            x1, y1 = poly[k]
            x2, y2 = poly[(k + 1) % m]
            ax, ay = -(y2 - y1), (x2 - x1)
            L = math.hypot(ax, ay)
            if L < 1e-6:
                continue
            ax /= L; ay /= L
            mina = min(x * ax + y * ay for x, y in pa)
            maxa = max(x * ax + y * ay for x, y in pa)
            minb = min(x * ax + y * ay for x, y in pb)
            maxb = max(x * ax + y * ay for x, y in pb)
            if min(maxa, maxb) - max(mina, minb) <= 0.010:
                return False
    return True

faces = []
for o in objs:
    if o.type != 'MESH':
        continue
    mw = o.matrix_world
    nm = mw.to_3x3().inverted_safe().transposed()
    mats = [m.name if m else "NONE" for m in o.data.materials]
    for p in o.data.polygons:
        if p.area < 0.01:
            continue
        verts = [mw @ o.data.vertices[vi].co for vi in p.vertices]
        c = mw @ p.center
        n = (nm @ p.normal).normalized()
        xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
        mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        faces.append((o.name, mname, c, n, verts, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))))

grid = defaultdict(list)
for i, f in enumerate(faces):
    bb = f[5]
    x0, x1 = int(math.floor(bb[0] / 3.0)), int(math.floor(bb[1] / 3.0))
    y0, y1 = int(math.floor(bb[2] / 3.0)), int(math.floor(bb[3] / 3.0))
    z0, z1 = int(math.floor(bb[4] / 3.0)), int(math.floor(bb[5] / 3.0))
    if (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1) > 200:
        continue
    for gx in range(x0, x1 + 1):
        for gy in range(y0, y1 + 1):
            for gz in range(z0, z1 + 1):
                grid[(gx, gy, gz)].append(i)

seen = set()
diff_pairs = Counter()
diff_samples = []
for idxs in grid.values():
    if len(idxs) < 2 or len(idxs) > 120:
        continue
    for a in range(len(idxs)):
        i = idxs[a]; fi = faces[i]
        for b in range(a + 1, len(idxs)):
            j = idxs[b]
            if (i, j) in seen:
                continue
            seen.add((i, j))
            fj = faces[j]
            if fi[1] == fj[1]:
                continue
            if fi[3].dot(fj[3]) < 0.999:
                continue
            if abs((fj[2] - fi[2]).dot(fi[3])) > 0.002:
                continue
            bb1, bb2 = fi[5], fj[5]
            if bb1[1] < bb2[0] or bb2[1] < bb1[0] or bb1[3] < bb2[2] or bb2[3] < bb1[2] or bb1[5] < bb2[4] or bb2[5] < bb1[4]:
                continue
            if poly2d_overlap(fi[4], fj[4], fi[3]):
                if abs(fi[3].z) > 0.99 and abs(fi[2].z) < 0.05:
                    continue
                k = tuple(sorted([f"{fi[0]}:{fi[1]}", f"{fj[0]}:{fj[1]}"]))
                diff_pairs[f"{k[0]} vs {k[1]}"] += 1
                if len(diff_samples) < 30:
                    rx, ry = fi[2].x - OX, fi[2].y - OY
                    uu = rx * COS_T + ry * SIN_T
                    vv = -rx * SIN_T + ry * COS_T
                    diff_samples.append({
                        "pair": f"{k[0]} vs {k[1]}",
                        "uvz": [round(uu, 2), round(vv, 2), round(fi[2].z, 2)],
                        "normal": [round(fi[3].x, 2), round(fi[3].y, 2), round(fi[3].z, 2)]
                    })

insp = {
    "asset_path": ASSET,
    "asset_sha256": digest,
    "scene": sc.name,
    "collection": COL_NAME,
    "expected_collection_present": col is not None,
    "stray_objects": stray,
    "asset_root": {
        "name": root.name,
        "loc": [round(x, 4) for x in root.location],
        "rot_deg": [round(math.degrees(x), 4) for x in root.rotation_euler],
        "scale": [round(x, 4) for x in root.scale],
    } if root else None,
    "object_count": len(objs),
    "mesh_count": mesh_cnt,
    "light_count": light_cnt,
    "bad_visible_lights": bad_lights,
    "cameras_in_asset": cams,
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x, 4) for x in mn],
    "bounds_max": [round(x, 4) for x in mx],
    "size_m": [round(x, 4) for x in (mx - mn)],
    "manifest_bounds": m_entry.get("bounds_world_m"),
    "packed_images": packed,
    "unpacked_images": unpacked,
    "external_libraries": ext_libs,
    "external_fonts": ext_fonts,
    "missing_material_objs": missing_mat,
    "materials_count": len(mats_used),
    "non_ground_diff_mat_coplanar_total": sum(diff_pairs.values()),
    "non_ground_diff_mat_coplanar_pairs": dict(diff_pairs.most_common(20)),
    "coplanar_samples": diff_samples,
}
with open(os.path.join(REV_DIR, "inspection_report.json"), "w") as f:
    json.dump(insp, f, indent=2)
print("LILY r01 INSPECTION:", json.dumps({
    "sha256": digest, "objs": len(objs), "meshes": mesh_cnt, "lights": light_cnt,
    "bad_lights": bad_lights, "stray": stray, "packed": packed, "unpacked": unpacked,
    "bounds_min": insp["bounds_min"], "bounds_max": insp["bounds_max"],
    "coplanar_total": insp["non_ground_diff_mat_coplanar_total"],
    "coplanar_pairs": insp["non_ground_diff_mat_coplanar_pairs"]
}, indent=2))

# 3. Independent Neutral Physical Daylight Renders (exposure=0.0, bg=0.16!)
def set_sky(sc, elev=36.0, az=210.0, strength=0.16):
    w = sc.world or bpy.data.worlds.new("VR_LILY_W")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = True
    sky.sun_elevation = math.radians(elev)
    sky.sun_rotation = math.radians(az)
    sky.air_density = 1.0
    bg.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

def setup_cycles(sc, rx=900, ry=580, samples=12, exposure=0.0):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.use_light_tree = True
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 5
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 3
    sc.cycles.transparent_max_bounces = 5
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = exposure

me = bpy.data.meshes.new("_VR_Ground")
c = uvz(-30.0, -50.0, -0.02)
s = 280.0
me.from_pydata([(c.x-s, c.y-s, -0.02), (c.x+s, c.y-s, -0.02), (c.x+s, c.y+s, -0.02), (c.x-s, c.y+s, -0.02)], [], [(0,1,2,3)])
gm = bpy.data.materials.new("_VR_GM")
gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.24, 0.28, 0.21, 1.0)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.90
me.materials.append(gm)
g = bpy.data.objects.new("_VR_Ground", me)
sc.collection.objects.link(g)

def set_cam(sc, loc, tgt, lens=28.0, ortho=None):
    for o in list(sc.collection.objects):
        if o.type == 'CAMERA':
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("_VR_Cam")
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 2000.0
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    co = bpy.data.objects.new("_VR_Cam", cd)
    sc.collection.objects.link(co)
    co.location = loc
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co

ext_views = [
    ("ext_01_north_portal", uvz(-4.0, 38.0, 4.0), uvz(-3.0, 0.0, 9.2), 28.0, None, 38.0, 210.0),
    ("ext_02_ne_auditorium", uvz(42.0, 38.0, 5.5), uvz(4.0, -10.0, 9.5), 28.0, None, 35.0, 225.0),
    ("ext_03_west_russell", uvz(-138.0, -21.0, 4.2), uvz(-93.7, -21.0, 7.2), 30.0, None, 36.0, 130.0),
    ("ext_04_se_south_bridge", uvz(72.0, -122.0, 26.0), uvz(6.0, -56.0, 7.5), 28.0, None, 36.0, 285.0),
    ("ext_05_roof_ortho", uvz(-32.0, -54.0, 180.0), uvz(-32.0, -54.0, 10.0), 35.0, 156.0, 48.0, 210.0),
]
for nm, loc, tgt, lens, oscale, el, az in ext_views:
    set_sky(sc, el, az, strength=0.16)
    setup_cycles(sc, rx=900, ry=760 if oscale else 580, samples=12, exposure=0.0)
    set_cam(sc, loc, tgt, lens=lens, ortho=oscale)
    sc.render.filepath = os.path.join(OUT_DIR, nm + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", nm)

# 100%-Native Interior Probes (neutral exposure=0.20)
set_sky(sc, 38.0, 185.0, strength=0.14)
setup_cycles(sc, rx=840, ry=540, samples=10, exposure=0.20)
int_views = [
    ("int_01_lobby_mural", uvz(0.0, -2.0, 2.75), uvz(0.0, -11.3, 2.75), 22.0),
    ("int_02_concourse", uvz(-11.5, -13.6, 2.75), uvz(14.0, -15.0, 2.55), 24.0),
    ("int_03_auditorium", uvz(23.5, -14.0, 6.2), uvz(28.0, -37.5, 3.3), 21.0),
    ("int_04_biome_lounge", uvz(-31.2, -10.8, 2.75), uvz(-22.5, -5.5, 2.15), 24.0),
    ("int_05_wet_lab", uvz(-85.0, -11.4, 2.80), uvz(-76.0, -6.2, 2.20), 22.0),
    ("int_06_stairwell_nw", uvz(-87.2, -11.6, 7.10), uvz(-89.4, -4.2, 6.60), 22.0),
]
for nm, loc, tgt, lens in int_views:
    set_cam(sc, loc, tgt, lens=lens)
    sc.render.filepath = os.path.join(OUT_DIR, nm + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", nm)

print("LILY r01 INDEPENDENT REVIEW COMPLETE!")
