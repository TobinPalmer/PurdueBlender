"""Independent second-pass geometry, portability, exact 2D-clipped SAT coplanar,
glazing, and neutral-daylight + 100%-native interior review for Mackey Arena (r02).
"""
import os, json, math, hashlib
from collections import defaultdict, Counter
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BID = "mackey_arena"
ASSET = os.path.abspath(f"modular/buildings/{BID}.blend")
COL_NAME = f"Asset_{BID}"
ROOT_NAME = f"AssetRoot_{BID}"
REV_DIR = os.path.abspath(f"audit/{BID}/second_pass/review_r02")
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

# 1. SHA-256
h = hashlib.sha256()
with open(ASSET, "rb") as f:
    for ch in iter(lambda: f.read(1 << 20), b""):
        h.update(ch)
digest = h.hexdigest()

# 2. Reopen saved asset
bpy.ops.wm.open_mainfile(filepath=ASSET)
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
light_objs = []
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
        light_objs.append(o)
        if o.visible_camera or o.visible_glossy or o.visible_transmission:
            bad_lights.append({
                "name": o.name,
                "vis_cam": o.visible_camera,
                "vis_glossy": o.visible_glossy,
                "vis_trans": o.visible_transmission,
            })
    elif o.type == 'CAMERA':
        cams.append(o.name)

packed = sorted([i.name for i in bpy.data.images if i.packed_file])
unpacked = [i.filepath for i in bpy.data.images if not i.packed_file and i.filepath]
ext_libs = [l.filepath for l in bpy.data.libraries]
ext_fonts = [f.filepath for f in bpy.data.fonts if f.filepath and f.filepath != "<builtin>" and not f.packed_file]

# Exact 2D-clipped SAT diff-material coplanar audit (area >= 0.005 m2, dist <= 0.004 m)
def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)

def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9
    def intersect(p1, p2, a, b):
        dcx, dcy = a[0] - b[0], a[1] - b[1]
        dpx, dpy = p1[0] - p2[0], p1[1] - p2[1]
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        denom = dcx * dpy - dcy * dpx
        if abs(denom) < 1e-12:
            return p2
        return ((n1 * dpx - n2 * dcx) / denom, (n1 * dpy - n2 * dcy) / denom)
    s = 0.0
    for i in range(len(clip)):
        x1, y1 = clip[i]; x2, y2 = clip[(i + 1) % len(clip)]
        s += x1 * y2 - x2 * y1
    if s < 0:
        clip = list(reversed(clip))
    output = list(subject)
    for i in range(len(clip)):
        if not output:
            return []
        a = clip[i]; b = clip[(i + 1) % len(clip)]
        inp = output; output = []
        S = inp[-1]
        for E in inp:
            if inside(E, a, b):
                if not inside(S, a, b):
                    output.append(intersect(S, E, a, b))
                output.append(E)
            elif inside(S, a, b):
                output.append(intersect(S, E, a, b))
            S = E
    return output

buckets = defaultdict(list)
for o in objs:
    if o.type != 'MESH':
        continue
    mw = o.matrix_world
    mats = [m.name if m else "NONE" for m in o.data.materials]
    verts = [mw @ v.co for v in o.data.vertices]
    for p in o.data.polygons:
        if p.area < 0.005 or len(p.vertices) < 3 or len(p.vertices) > 10:
            continue
        pts3 = [verts[vi] for vi in p.vertices]
        n = (pts3[1] - pts3[0]).cross(pts3[2] - pts3[0])
        nl = n.length
        if nl < 1e-9:
            continue
        n /= nl
        if (n.x < -1e-4) or (abs(n.x) <= 1e-4 and n.y < -1e-4) or (abs(n.x) <= 1e-4 and abs(n.y) <= 1e-4 and n.z < 0):
            cn = -n
        else:
            cn = n
        d = cn.dot(pts3[0])
        key = (round(cn.x, 2), round(cn.y, 2), round(cn.z, 2), round(d * 100.0))
        mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        xs = [v.x for v in pts3]; ys = [v.y for v in pts3]; zs = [v.z for v in pts3]
        buckets[key].append((o.name, mname, n, d, pts3, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))))

overlaps = []
for key, faces in buckets.items():
    if len(faces) < 2 or len(faces) > 1200:
        continue
    cn = Vector((key[0], key[1], key[2]))
    if cn.length < 1e-6:
        continue
    cn.normalize()
    up = Vector((0, 0, 1)) if abs(cn.z) < 0.9 else Vector((1, 0, 0))
    u = cn.cross(up).normalized()
    v = cn.cross(u).normalized()
    nf = len(faces)
    for i in range(nf):
        o1, m1, n1, d1, pts1, bb1 = faces[i]
        for j in range(i + 1, nf):
            o2, m2, n2, d2, pts2, bb2 = faces[j]
            if m1 == m2:
                continue
            if abs(d1 - d2) > 0.004:
                continue
            if n1.dot(n2) < 0.998:
                continue
            if bb1[1] < bb2[0] + 1e-4 or bb2[1] < bb1[0] + 1e-4:
                continue
            if bb1[3] < bb2[2] + 1e-4 or bb2[3] < bb1[2] + 1e-4:
                continue
            if bb1[5] < bb2[4] + 1e-4 or bb2[5] < bb1[4] + 1e-4:
                continue
            p1 = [(p.dot(u), p.dot(v)) for p in pts1]
            p2 = [(p.dot(u), p.dot(v)) for p in pts2]
            area = poly_area_2d(clip_poly_2d(p1, p2))
            if area >= 0.005:
                ctr = sum(pts1, Vector()) / len(pts1)
                if abs(n1.z) > 0.99 and abs(ctr.z) < 0.05:
                    continue
                overlaps.append({
                    "a": f"{o1}:{m1}", "b": f"{o2}:{m2}",
                    "area_m2": round(area, 4),
                    "delta_mm": round(abs(d1 - d2) * 1000.0, 2),
                    "normal": [round(n1.x, 3), round(n1.y, 3), round(n1.z, 3)],
                    "center": [round(ctr.x, 2), round(ctr.y, 2), round(ctr.z, 2)],
                })

overlaps.sort(key=lambda x: -x["area_m2"])
pair_counts = Counter(f"{min(x['a'], x['b'])} vs {max(x['a'], x['b'])}" for x in overlaps)

# Glazing obstruction raycast
ext_wall_bm = bmesh.new()
glass_polys = []
for o in objs:
    if o.type != "MESH":
        continue
    mw = o.matrix_world
    mats = [m.name if m else "" for m in o.data.materials]
    has_glass = any("glass" in m.lower() or "glaz" in m.lower() for m in mats)
    is_opaque = any(k in o.name.lower() for k in ("wall", "brick", "slab", "floor", "roof", "shell", "drum", "dome", "concourse", "annex", "block", "tower", "apse", "sdac", "gym"))
    bm_t = bmesh.new()
    bm_t.from_mesh(o.data)
    bm_t.transform(mw)
    bm_t.faces.ensure_lookup_table()
    if has_glass:
        for f in bm_t.faces:
            mname = mats[f.material_index] if f.material_index < len(mats) else ""
            if ("glass" in mname.lower() or "glaz" in mname.lower()) and f.calc_area() > 0.15 and abs(f.normal.z) < 0.35:
                glass_polys.append((o.name, f.index, f.calc_center_median().copy(), f.normal.copy(), f.calc_area(), mname))
    if is_opaque and not ("glass" in o.name.lower() or "window" in o.name.lower() or "railing" in o.name.lower()):
        del_f = [f for f in bm_t.faces if "glass" in (mats[f.material_index] if f.material_index < len(mats) else "").lower()]
        if del_f:
            bmesh.ops.delete(bm_t, geom=del_f, context="FACES")
        me_t = bpy.data.meshes.new("_tmp_mw")
        bm_t.to_mesh(me_t)
        ext_wall_bm.from_mesh(me_t)
        bpy.data.meshes.remove(me_t)
    bm_t.free()

bvh_w = BVHTree.FromBMesh(ext_wall_bm)
ext_wall_bm.free()

blocked = []
for oname, fidx, c, n, area, mname in glass_polys:
    for sign in (1.0, -1.0):
        hit, hn, hidx, dist = bvh_w.ray_cast(c + n * (sign * 0.04), n * sign, 0.22)
        if hit is not None:
            blocked.append({
                "obj": oname, "mat": mname, "area": round(area, 3),
                "center": [round(v, 2) for v in c], "hit_dist": round(dist, 4),
            })

insp = {
    "asset_path": f"modular/buildings/{BID}.blend",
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
    "light_count": len(light_objs),
    "bad_visible_lights": bad_lights,
    "cameras_in_asset": cams,
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x, 4) for x in mn],
    "bounds_max": [round(x, 4) for x in mx],
    "size_m": [round(x, 4) for x in (mx - mn)],
    "materials_count": len(mats_used),
    "packed_images": packed,
    "unpacked_images": unpacked,
    "external_libraries": ext_libs,
    "external_fonts": ext_fonts,
    "missing_material_objs": missing_mat,
    "non_ground_diff_mat_coplanar_total": len(overlaps),
    "non_ground_diff_mat_coplanar_top": dict(pair_counts.most_common(20)),
    "coplanar_samples": overlaps[:25],
    "glazing_checked": len(glass_polys),
    "blocked_glazing_count": len(blocked),
    "blocked_glazing_sample": blocked[:15],
}
with open(os.path.join(REV_DIR, "inspection_report.json"), "w") as f:
    json.dump(insp, f, indent=2)
print("MACKEY r02 INSPECTION:", json.dumps({
    "sha256": digest, "objs": len(objs), "meshes": mesh_cnt, "lights": len(light_objs),
    "bad_lights": len(bad_lights), "stray": len(stray), "packed": len(packed), "unpacked": len(unpacked),
    "bounds_min": insp["bounds_min"], "bounds_max": insp["bounds_max"],
    "coplanar_total": len(overlaps), "glazing_checked": len(glass_polys), "blocked": len(blocked),
}, indent=2), flush=True)

# 3. Independent Neutral Physical Daylight + 100%-Native Interior Renders
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 10
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.06
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 3
sc.cycles.transparent_max_bounces = 4
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'None'

w = bpy.data.worlds.new("VER3_MACK_W")
sc.world = w
w.use_nodes = True
wn = w.node_tree
wn.nodes.clear()
wout = wn.nodes.new("ShaderNodeOutputWorld")
bg = wn.nodes.new("ShaderNodeBackground")
sky = wn.nodes.new("ShaderNodeTexSky")
sky.sky_type = 'MULTIPLE_SCATTERING'
sky.sun_disc = True
sky.sun_elevation = math.radians(36.0)
sky.sun_rotation = math.radians(210.0)
bg.inputs["Strength"].default_value = 0.16
wn.links.new(sky.outputs["Color"], bg.inputs["Color"])
wn.links.new(bg.outputs["Background"], wout.inputs["Surface"])

bpy.ops.mesh.primitive_plane_add(size=800.0, location=(0.0, 20.0, -0.02))
gnd = bpy.context.active_object
gm = bpy.data.materials.new("VER3_MACK_G")
gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.34, 0.35, 0.35, 1.0)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
gnd.data.materials.append(gm)

cd = bpy.data.cameras.new("VER3_MACK_Cam")
co = bpy.data.objects.new("VER3_MACK_Cam", cd)
sc.collection.objects.link(co)
sc.camera = co

def render_view(fn, pos, tgt, lens=24.0, ortho=None, rot_ov=None, rx=840, ry=540, exp=0.0):
    co.location = Vector(pos)
    if rot_ov is not None:
        co.rotation_euler = rot_ov
    else:
        co.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    if ortho is not None:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho; cd.clip_start = 0.2; cd.clip_end = 400.0
    else:
        cd.type = 'PERSP'; cd.lens = lens; cd.clip_start = 0.10; cd.clip_end = 600.0
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.view_settings.exposure = exp
    sc.render.filepath = os.path.join(OUT_DIR, fn)
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", fn, flush=True)

ext_shots = [
    ("ext_01_sw_hero.png", (-62.0, -98.0, 2.4), (-5.0, -25.0, 12.0), 22.0, None, None, 210.0),
    ("ext_02_east_curved.png", (102.0, -13.0, 3.2), (62.0, -13.0, 7.5), 24.0, None, None, 110.0),
    ("ext_03_ne_north_apse.png", (92.0, 168.0, 5.5), (48.0, 115.0, 7.5), 26.0, None, None, 40.0),
    ("ext_04_roof_ortho.png", (4.0, 30.0, 220.0), (4.0, 30.0, 0.0), 35.0, 232.0, (0.0, 0.0, 0.0), 195.0),
]
for fn, pos, tgt, lens, ortho, rot_ov, az in ext_shots:
    sky.sun_elevation = math.radians(65.0 if ortho else 38.0)
    sky.sun_rotation = math.radians(az)
    bg.inputs["Strength"].default_value = 0.16
    render_view(fn, pos, tgt, lens=lens, ortho=ortho, rot_ov=rot_ov,
                rx=720 if ortho else 840, ry=960 if ortho else 540, exp=0.0)

# 100%-native interior spot checks + concourse probe
sky.sun_elevation = math.radians(36.0)
sky.sun_rotation = math.radians(210.0)
bg.inputs["Strength"].default_value = 0.16
int_shots = [
    ("int_01_arena_bowl.png", (-34.0, -34.0, 11.5), (4.0, -12.0, 5.5), 18.0),
    ("int_02_keady_court.png", (-16.5, -22.5, 2.2), (10.0, -13.5, 3.5), 19.0),
    ("int_03_sdac_atrium.png", (18.5, 42.0, 2.0), (29.0, 50.5, 5.0), 19.0),
    ("int_04_spurgeon_club.png", (58.5, -18.5, 7.0), (51.0, 4.0, 6.8), 19.0),
    ("int_05_locker_room.png", (54.2, -52.5, 1.8), (54.2, -33.0, 1.8), 19.0),
    ("int_06_restroom.png", (54.6, 18.8, 1.7), (48.5, 17.5, 1.4), 19.0),
    ("int_07_practice_gym.png", (29.0, 64.0, 2.5), (42.0, 90.0, 3.5), 19.0),
]
for fn, pos, tgt, lens in int_shots:
    render_view(fn, pos, tgt, lens=lens, rx=820, ry=520, exp=0.28)

print("MACKEY r02 INDEPENDENT REVIEW COMPLETE!", flush=True)
