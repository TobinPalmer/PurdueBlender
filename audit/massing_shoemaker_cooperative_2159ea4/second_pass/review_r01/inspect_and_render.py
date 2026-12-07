import bpy, bmesh, os, json, math, hashlib
from collections import defaultdict
from mathutils import Vector

ASSET = "modular/buildings/massing_shoemaker_cooperative_2159ea4.blend"
COL_NAME = "Asset_massing_shoemaker_cooperative_2159ea4"
ROOT_NAME = "AssetRoot_massing_shoemaker_cooperative_2159ea4"
REV_DIR = os.path.abspath("audit/massing_shoemaker_cooperative_2159ea4/second_pass/review_r01")
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

CX = 346.4000
CY = -50.1382
THETA = math.radians(38.5604)
UX, UY = math.cos(THETA), math.sin(THETA)
VX, VY = -UY, UX

def uvz(u, v, z):
    return Vector((CX + u * UX + v * VX, CY + u * UY + v * VY, z))

# 1. SHA-256
h = hashlib.sha256()
with open(ASSET, "rb") as f:
    for chunk in iter(lambda: f.read(1 << 20), b""):
        h.update(chunk)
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
lights = []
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
        lights.append({
            "name": o.name, "type": o.data.type, "energy": round(o.data.energy, 2),
            "loc": [round(x, 2) for x in o.location],
            "vis_cam": o.visible_camera, "vis_glossy": o.visible_glossy, "vis_trans": o.visible_transmission
        })
        if o.visible_camera or o.visible_glossy or o.visible_transmission:
            bad_lights.append(o.name)
    elif o.type == 'CAMERA':
        cams.append(o.name)

packed = [i.name for i in bpy.data.images if i.packed_file]
unpacked = [i.name for i in bpy.data.images if not i.packed_file and i.filepath]
ext_libs = [l.filepath for l in bpy.data.libraries]
ext_fonts = [f.filepath for f in bpy.data.fonts if f.filepath and f.filepath != "<builtin>" and not f.packed_file]
text_scripts = [t.name for t in bpy.data.texts]

manifest = json.load(open("modular/manifest.json"))
m_entry = [x for x in manifest["assets"] if x["id"] == "massing_shoemaker_cooperative_2159ea4"][0]

# --- True-2D Coplanar SAT Check ---
def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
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
        x1, y1 = clip[i]
        x2, y2 = clip[(i + 1) % len(clip)]
        s += x1 * y2 - x2 * y1
    if s < 0:
        clip = list(reversed(clip))
    output = list(subject)
    for i in range(len(clip)):
        if not output:
            return []
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        inp = output
        output = []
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

def check_coplanar():
    buckets = defaultdict(list)
    for o in objs:
        if o.type != 'MESH':
            continue
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        mw = oe.matrix_world
        mats = [m.name if m else "NONE" for m in o.data.materials]
        verts = [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            if p.area < 1e-4 or len(p.vertices) < 3:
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
            key = (round(cn.x, 2), round(cn.y, 2), round(cn.z, 2), round(d * 200.0))
            mat_name = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            mnx = min(v.x for v in pts3); mxx = max(v.x for v in pts3)
            mny = min(v.y for v in pts3); mxy = max(v.y for v in pts3)
            mnz = min(v.z for v in pts3); mxz = max(v.z for v in pts3)
            buckets[key].append((o.name, mat_name, n, d, pts3, (mnx, mxx, mny, mxy, mnz, mxz)))
        oe.to_mesh_clear()

    overlaps = []
    for key, faces in buckets.items():
        if len(faces) < 2 or len(faces) > 800:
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
                if abs(d1 - d2) > 0.002:
                    continue
                if n1.dot(n2) < 0.999:
                    continue
                if bb1[1] < bb2[0] + 1e-4 or bb2[1] < bb1[0] + 1e-4:
                    continue
                if bb1[3] < bb2[2] + 1e-4 or bb2[3] < bb1[2] + 1e-4:
                    continue
                if bb1[5] < bb2[4] + 1e-4 or bb2[5] < bb1[4] + 1e-4:
                    continue
                if len(pts1) <= 8 and len(pts2) <= 8:
                    p1 = [(p.dot(u), p.dot(v)) for p in pts1]
                    p2 = [(p.dot(u), p.dot(v)) for p in pts2]
                    area = poly_area_2d(clip_poly_2d(p1, p2))
                    if area > 0.002:
                        ctr = sum(pts1, Vector()) / len(pts1)
                        overlaps.append({
                            "obj1": o1, "mat1": m1,
                            "obj2": o2, "mat2": m2,
                            "area_m2": round(area, 4),
                            "delta_d_m": round(abs(d1 - d2), 5),
                            "normal": [round(n1.x, 3), round(n1.y, 3), round(n1.z, 3)],
                            "center": [round(ctr.x, 2), round(ctr.y, 2), round(ctr.z, 2)],
                            "ground_z0": (abs(n1.z) > 0.99 and abs(ctr.z) < 0.05)
                        })
    overlaps.sort(key=lambda x: x["area_m2"], reverse=True)
    return overlaps

overlaps = check_coplanar()
non_ground = [x for x in overlaps if not x["ground_z0"]]
by_pair = defaultdict(int)
for x in non_ground:
    k = f"{min(x['mat1'], x['mat2'])} <-> {max(x['mat1'], x['mat2'])}"
    by_pair[k] += 1

coplanar_report = {
    "total_diff_mat_overlaps": len(overlaps),
    "non_ground_diff_mat_overlaps": len(non_ground),
    "counts_by_material_pair": dict(sorted(by_pair.items(), key=lambda kv: -kv[1])[:25]),
    "top_non_ground": non_ground[:35],
}
with open(os.path.join(REV_DIR, "coplanar_sat_audit.json"), "w") as f:
    json.dump(coplanar_report, f, indent=2)

insp = {
    "asset_path": ASSET,
    "asset_sha256": digest,
    "scenes": [s.name for s in bpy.data.scenes],
    "active_scene": sc.name,
    "collections": [c.name for c in bpy.data.collections],
    "expected_collection_present": col is not None,
    "stray_objects_outside_collection": stray,
    "asset_root": {
        "name": root.name,
        "loc": [round(x, 4) for x in root.location],
        "rot_deg": [round(math.degrees(x), 4) for x in root.rotation_euler],
        "scale": [round(x, 4) for x in root.scale],
    } if root else None,
    "object_count": len(objs),
    "mesh_object_count": mesh_cnt,
    "light_count": len(lights),
    "bad_visible_lights": bad_lights,
    "cameras_in_asset": cams,
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x, 4) for x in mn],
    "bounds_max": [round(x, 4) for x in mx],
    "size_m": [round(x, 4) for x in (mx - mn)],
    "manifest_entry": m_entry,
    "packed_images": packed,
    "unpacked_images": unpacked,
    "external_libraries": ext_libs,
    "external_fonts": ext_fonts,
    "text_scripts": text_scripts,
    "missing_material_objs": missing_mat,
    "materials_count": len(mats_used),
    "non_ground_diff_mat_coplanar_overlaps": len(non_ground),
}
with open(os.path.join(REV_DIR, "inspection_report.json"), "w") as f:
    json.dump(insp, f, indent=2)
print("SOSH r01 INSPECTION:", json.dumps({
    "sha256": digest,
    "objs": len(objs), "meshes": mesh_cnt, "lights": len(lights), "bad_lights": bad_lights,
    "stray": stray, "packed": packed, "unpacked": unpacked,
    "bounds_min": insp["bounds_min"], "bounds_max": insp["bounds_max"],
    "non_ground_coplanar": len(non_ground),
    "top_pairs": coplanar_report["counts_by_material_pair"],
}, indent=2))

# 3. Independent Neutral Physical Sky Renders
def setup_world(sc, elev=36.0, rot=140.0, strength=0.16):
    w = bpy.data.worlds.new("VR_SOSH_W")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(elev)
    sky.sun_rotation = math.radians(rot)
    sky.air_density = 1.0
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.world = w

def setup_scene(sc, rx=900, ry=600, samples=14, exposure=0.0):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.04
    sc.cycles.use_light_tree = True
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = exposure

# Exterior-only ground skirt (does not block basement!)
bm_g = bmesh.new()
def add_ground_rect(u0, u1, v0, v1, z=-0.02):
    vs = [bm_g.verts.new(uvz(u, v, z)) for (u, v) in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    bm_g.faces.new(vs)
add_ground_rect(-200.0, 200.0, 14.18, 200.0)
add_ground_rect(-200.0, 200.0, -200.0, -8.90)
add_ground_rect(8.67, 200.0, -8.90, 14.18)
add_ground_rect(-200.0, -8.36, -8.90, 14.18)
add_ground_rect(7.52, 8.67, -8.90, 3.05)
add_ground_rect(-8.36, -4.00, -2.92, 14.18)
add_ground_rect(-8.36, -3.84, -8.90, -5.41)
me_g = bpy.data.meshes.new("VR_SOSH_GroundMesh")
bm_g.to_mesh(me_g)
bm_g.free()
g = bpy.data.objects.new("VR_SOSH_Ground", me_g)
sc.collection.objects.link(g)
gm = bpy.data.materials.new("VR_SOSH_GM")
gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.25, 0.29, 0.23, 1.0)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.90
g.data.materials.append(gm)

def add_cam(sc, loc, tgt, lens=28, ortho=None):
    for o in list(sc.collection.objects):
        if o.type == 'CAMERA':
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("VR_SOSH_Cam")
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 1000.0
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    co = bpy.data.objects.new("VR_SOSH_Cam", cd)
    sc.collection.objects.link(co)
    co.location = Vector(loc)
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    return co

setup_scene(sc, rx=900, ry=600, samples=14, exposure=0.0)
ext_views = [
    ("ext_01_nw_hero", uvz(12.5, 29.5, 2.5), uvz(2.8, 12.0, 4.4), 30, None, 130.0),
    ("ext_02_ne_portal", uvz(17.5, 1.0, 2.3), uvz(7.5, 1.4, 2.7), 32, None, 65.0),
    ("ext_03_sign_closeup", uvz(6.2, 20.6, 1.42), uvz(5.2, 16.5, 1.38), 36, None, 130.0),
    ("ext_04_sw_rear_wing", uvz(-22.5, -3.5, 4.5), uvz(-2.5, 1.5, 4.0), 28, None, 250.0),
    ("ext_05_se_rear_oblique", uvz(16.0, -24.0, 4.8), uvz(1.8, -4.0, 4.5), 28, None, 325.0),
    ("ext_06_roof_ortho", uvz(1.5, 2.5, 55.0), uvz(1.5, 2.5, 4.0), 35, 31.0, 120.0),
]
for nm, loc, tgt, lens, ortho, srot in ext_views:
    setup_world(sc, elev=36.0, rot=srot, strength=0.16)
    add_cam(sc, loc, tgt, lens=lens, ortho=ortho)
    sc.render.filepath = os.path.join(OUT_DIR, nm + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", nm)

# 100%-Native Interior Probes (neutral physical sky + building's own native lights)
setup_world(sc, elev=34.0, rot=125.0, strength=0.14)
setup_scene(sc, rx=900, ry=600, samples=14, exposure=0.12)
int_views = [
    ("int_01_foyer", uvz(5.2, 1.7, 2.15), uvz(5.2, -1.95, 2.00), 28),
    ("int_02_bum_room", uvz(5.8, 9.6, 2.25), uvz(-1.5, 11.7, 1.90), 20),
    ("int_03_bum_neon", uvz(-1.0, 9.8, 2.25), uvz(4.6, 13.6, 2.05), 22),
    ("int_04_living_arches", uvz(7.4, 3.8, 2.25), uvz(4.6, 9.6, 2.05), 22),
    ("int_05_basement_dining", uvz(7.4, 4.0, -0.55), uvz(3.6, 11.2, -0.95), 22),
    ("int_06_basement_kitchen", uvz(0.6, 4.0, -0.55), uvz(-2.2, 11.2, -0.85), 22),
    ("int_07_1f_study", uvz(1.2, 2.4, 2.25), uvz(-2.0, 7.8, 1.85), 22),
    ("int_08_2f_bedroom", uvz(1.3, 13.2, 5.45), uvz(-2.8, 9.6, 4.95), 22),
    ("int_09_2f_balcony", uvz(7.6, 9.9, 5.45), uvz(8.0, 14.0, 5.10), 22),
]
for nm, loc, tgt, lens in int_views:
    add_cam(sc, loc, tgt, lens=lens)
    sc.render.filepath = os.path.join(OUT_DIR, nm + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", nm)

print("SOSH r01 INDEPENDENT REVIEW RENDERS COMPLETE!")
