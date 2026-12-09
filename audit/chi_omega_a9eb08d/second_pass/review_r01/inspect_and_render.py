"""Independent second-pass geometry, portability, exact 2D-clipped SAT coplanar,
glazing, and neutral-daylight + 100%-native interior review for Chi Omega (r01).
"""
import os, json, math, hashlib
from collections import defaultdict, Counter
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BID = "massing_chi_omega_a9eb08d"
ASSET = os.path.abspath(f"modular/buildings/{BID}.blend")
COL_NAME = f"Asset_{BID}"
ROOT_NAME = f"AssetRoot_{BID}"
REV_DIR = os.path.abspath(f"audit/{BID}/second_pass/review_r01")
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

OX = -336.039915
OY = 113.894891
THETA = math.radians(-0.135665)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

def uvz(u, v, z=0.0):
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))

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

# Strict exact 2D-clipped SAT diff-material coplanar audit (area >= 0.005 m2, dist <= 0.004 m)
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
        nk = (round(cn.x, 2), round(cn.y, 2), round(cn.z, 2))
        dk = round(d * 100.0)
        mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        xs = [v.x for v in pts3]; ys = [v.y for v in pts3]; zs = [v.z for v in pts3]
        item = (o.name, mname, n, d, pts3, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
        for off in (-1, 0, 1):
            buckets[(nk, dk + off)].append(item)

overlaps = []
seen = set()
for (nk, dk), faces in buckets.items():
    if len(faces) < 2 or len(faces) > 1200:
        continue
    cn = Vector(nk)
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
            pid = (id(pts1), id(pts2)) if id(pts1) < id(pts2) else (id(pts2), id(pts1))
            if pid in seen:
                continue
            seen.add(pid)
            p1 = [(p.dot(u), p.dot(v)) for p in pts1]
            p2 = [(p.dot(u), p.dot(v)) for p in pts2]
            area = poly_area_2d(clip_poly_2d(p1, p2))
            if area >= 0.005:
                ctr = sum(pts1, Vector()) / len(pts1)
                if abs(n1.z) > 0.99 and abs(ctr.z) < 0.05:
                    continue
                rx, ry = ctr.x - OX, ctr.y - OY
                lu = rx * COS_T + ry * SIN_T
                lv = -rx * SIN_T + ry * COS_T
                overlaps.append({
                    "a": f"{o1}:{m1}", "b": f"{o2}:{m2}",
                    "area_m2": round(area, 4),
                    "delta_mm": round(abs(d1 - d2) * 1000.0, 2),
                    "normal": [round(n1.x, 3), round(n1.y, 3), round(n1.z, 3)],
                    "uvz": [round(lu, 2), round(lv, 2), round(ctr.z, 2)],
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
    bm_t = bmesh.new()
    bm_t.from_mesh(o.data)
    bm_t.transform(mw)
    bm_t.faces.ensure_lookup_table()
    if has_glass:
        for f in bm_t.faces:
            mname = mats[f.material_index] if f.material_index < len(mats) else ""
            if ("glass" in mname.lower() or "glaz" in mname.lower()) and "mirror" not in mname.lower() and f.calc_area() > 0.12 and abs(f.normal.z) < 0.35:
                glass_polys.append((o.name, f.index, f.calc_center_median().copy(), f.normal.copy(), f.calc_area(), mname))
    if "furn" not in o.name.lower() and "light" not in o.name.lower():
        del_f = [f for f in bm_t.faces if any(k in (mats[f.material_index] if f.material_index < len(mats) else "").lower() for k in ("glass", "glaz", "mirror"))]
        if del_f:
            bmesh.ops.delete(bm_t, geom=del_f, context="FACES")
        me_t = bpy.data.meshes.new("_tmp_co")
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
            rx, ry = c.x - OX, c.y - OY
            lu = rx * COS_T + ry * SIN_T
            lv = -rx * SIN_T + ry * COS_T
            blocked.append({
                "obj": oname, "mat": mname, "area": round(area, 3),
                "uvz": [round(lu, 2), round(lv, 2), round(c.z, 2)], "hit_dist": round(dist, 4),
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
    "blocked_glazing_sample": blocked[:20],
}
with open(os.path.join(REV_DIR, "inspection_report.json"), "w") as f:
    json.dump(insp, f, indent=2)
print("CHI OMEGA r01 INSPECTION:", json.dumps({
    "sha256": digest, "objs": len(objs), "meshes": mesh_cnt, "lights": len(light_objs),
    "bad_lights": len(bad_lights), "stray": len(stray), "packed": len(packed), "unpacked": len(unpacked),
    "bounds_min": insp["bounds_min"], "bounds_max": insp["bounds_max"],
    "coplanar_total": len(overlaps), "glazing_checked": len(glass_polys), "blocked": len(blocked),
}, indent=2), flush=True)

# 3. Neutral Physical Daylight + 100%-Native Interior Renders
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
sc.view_settings.exposure = 0.0

w = bpy.data.worlds.new("VER3_CO_W")
sc.world = w
w.use_nodes = True
wn = w.node_tree
wn.nodes.clear()
wout = wn.nodes.new("ShaderNodeOutputWorld")
bg = wn.nodes.new("ShaderNodeBackground")
sky = wn.nodes.new("ShaderNodeTexSky")
sky.sky_type = 'MULTIPLE_SCATTERING'
sky.sun_disc = True
sky.sun_elevation = math.radians(38.0)
sky.sun_rotation = math.radians(245.0)
sky.air_density = 1.1
bg.inputs["Strength"].default_value = 0.16
wn.links.new(sky.outputs["Color"], bg.inputs["Color"])
wn.links.new(bg.outputs["Background"], wout.inputs["Surface"])

bm_g = bmesh.new()
bmesh.ops.create_grid(bm_g, x_segments=1, y_segments=1, size=90.0)
cg = uvz(12.5, 14.0, -0.02)
for v in bm_g.verts:
    v.co += cg
mg = bpy.data.meshes.new("VER3_CO_G")
bm_g.to_mesh(mg); bm_g.free()
gm = bpy.data.materials.new("VER3_CO_GM")
gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.20, 0.11, 1.0)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
mg.materials.append(gm)
og = bpy.data.objects.new("VER3_CO_G", mg)
sc.collection.objects.link(og)

cd = bpy.data.cameras.new("VER3_CO_Cam")
co = bpy.data.objects.new("VER3_CO_Cam", cd)
sc.collection.objects.link(co)
sc.camera = co

def render_view(fn, pos, tgt, lens=28.0, ortho=None, rx=840, ry=540):
    e = uvz(*pos); t = uvz(*tgt)
    co.location = e
    co.rotation_euler = (t - e).to_track_quat('-Z', 'Y').to_euler()
    if ortho is not None:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    else:
        cd.type = 'PERSP'; cd.lens = lens
    cd.clip_start = 0.08; cd.clip_end = 500.0
    sc.render.resolution_x = rx; sc.render.resolution_y = ry
    sc.render.filepath = os.path.join(OUT_DIR, fn)
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", fn, flush=True)

ext_shots = [
    ("ext_01_west_front.png", (-22.0, 11.4, 3.2), (6.0, 11.4, 5.8), 32.0, None, 245.0),
    ("ext_02_south_5th_st.png", (12.4, -22.5, 3.2), (12.4, 4.0, 5.4), 30.0, None, 210.0),
    ("ext_03_ne_north_oblique.png", (45.0, 44.0, 6.0), (16.0, 18.0, 5.2), 32.0, None, 40.0),
    ("ext_04_roof_ortho.png", (12.2, 15.0, 55.0), (12.2, 15.0, 0.0), 35.0, 42.0, 225.0),
]
for fn, pos, tgt, lens, ortho, az in ext_shots:
    sky.sun_rotation = math.radians(az)
    bg.inputs["Strength"].default_value = 0.16
    render_view(fn, pos, tgt, lens=lens, ortho=ortho, rx=760 if ortho else 840, ry=760 if ortho else 540)

bg.inputs["Strength"].default_value = 0.14
sky.sun_rotation = math.radians(225.0)
int_shots = [
    ("int_01_f1_foyer.png", (1.65, 10.60, 1.85), (9.80, 12.20, 2.25), 22.0),
    ("int_02_f1_parlor.png", (1.10, 5.20, 1.85), (8.40, 5.60, 1.80), 20.0),
    ("int_03_f1_kitchen.png", (22.60, 18.60, 1.85), (13.80, 23.40, 1.65), 20.0),
    ("int_04_f2_stair_gallery.png", (2.40, 10.60, 5.75), (10.40, 13.80, 5.75), 21.0),
    ("int_05_f2_bath.png", (15.20, 18.90, 5.70), (15.00, 25.80, 5.55), 20.0),
    ("int_06_f3_dormer_suite.png", (13.20, 5.10, 8.95), (21.50, 3.30, 8.85), 21.0),
]
for fn, pos, tgt, lens in int_shots:
    render_view(fn, pos, tgt, lens=lens, rx=820, ry=520)

print("CHI OMEGA r01 INDEPENDENT REVIEW COMPLETE!", flush=True)
