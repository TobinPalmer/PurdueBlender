import bpy, bmesh, os, json, math, hashlib
from mathutils import Vector

BLEND_REL = "modular/buildings/massing_islamic_societyof_greater_lafayette_0130012.blend"
OUT_DIR = "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02"
RENDER_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDER_DIR, exist_ok=True)

with open(BLEND_REL, "rb") as f:
    sha256 = hashlib.sha256(f.read()).hexdigest()

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_REL))
sc = bpy.context.scene

exp_col = "Asset_massing_islamic_societyof_greater_lafayette_0130012"
col = bpy.data.collections.get(exp_col)
col_objs = set(col.all_objects) if col else set()
leaked = [o.name for o in sc.objects if o not in col_objs]

meshes = [o for o in col_objs if o.type == "MESH"]
lights = [o for o in col_objs if o.type == "LIGHT"]
empties = [o for o in col_objs if o.type == "EMPTY"]
cams = [o for o in bpy.data.objects if o.type == "CAMERA"]

bad_lights = []
for l in lights:
    if l.visible_camera or l.visible_glossy or l.visible_transmission:
        bad_lights.append({
            "name": l.name,
            "cam": l.visible_camera,
            "glossy": l.visible_glossy,
            "trans": l.visible_transmission,
        })

packed_imgs, unpacked_imgs = [], []
for img in bpy.data.images:
    if img.name in ("Render Result", "Viewer Node"):
        continue
    if img.packed_file is not None:
        packed_imgs.append(img.name)
    else:
        unpacked_imgs.append({"name": img.name, "filepath": img.filepath})

ext_libs = [lib.filepath for lib in bpy.data.libraries]
ext_fonts = [f.filepath for f in bpy.data.fonts if f.filepath and f.filepath != "<builtin>" and f.packed_file is None]

bmin = Vector((1e9, 1e9, 1e9))
bmax = Vector((-1e9, -1e9, -1e9))
total_verts = 0
total_faces = 0
for o in meshes:
    total_verts += len(o.data.vertices)
    total_faces += len(o.data.polygons)
    mw = o.matrix_world
    for v in o.data.vertices:
        p = mw @ v.co
        for i in range(3):
            if p[i] < bmin[i]: bmin[i] = p[i]
            if p[i] > bmax[i]: bmax[i] = p[i]

OX, OY = -441.815911, -224.345195
UX, UY = 0.999556, -0.029810
VX, VY = 0.029810, 0.999556

def uvz(u, v, z):
    return Vector((OX + u * UX + v * VX, OY + u * UY + v * VY, z))

def w_to_uv(p):
    dx, dy = p.x - OX, p.y - OY
    return (dx * UX + dy * UY, dx * VX + dy * VY, p.z)

# Exact 2D Sutherland-Hodgman SAT coplanar check (<= 5.0 mm, area >= 0.005 m^2, same-facing dot >= 0.99)
def clip_poly_2d(subject, clip_poly):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9
    def intersect(p1, p2, a, b):
        dc = (a[0] - b[0], a[1] - b[1])
        dp = (p1[0] - p2[0], p1[1] - p2[1])
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        denom = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(denom) < 1e-12:
            return p2
        return ((n1 * dp[0] - n2 * dc[0]) / denom, (n1 * dp[1] - n2 * dc[1]) / denom)
    output = list(subject)
    for i in range(len(clip_poly)):
        if not output:
            return []
        a = clip_poly[i]
        b = clip_poly[(i + 1) % len(clip_poly)]
        inp = output
        output = []
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    output.append(intersect(s, e, a, b))
                output.append(e)
            elif inside(s, a, b):
                output.append(intersect(s, e, a, b))
            s = e
    return output

def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    s = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        s += x1 * y2 - x2 * y1
    return 0.5 * s

def basis_from_n(n):
    up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    u = n.cross(up).normalized()
    v = n.cross(u).normalized()
    return u, v

faces = []
for o in meshes:
    me = o.data
    mw = o.matrix_world
    nm = mw.to_3x3().inverted_safe().transposed()
    mats = [m.name if m else "NONE" for m in me.materials]
    for p in me.polygons:
        if p.area < 0.004:
            continue
        mat = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        pts = [mw @ me.vertices[vi].co for vi in p.vertices]
        n = (nm @ p.normal).normalized()
        xs = [q.x for q in pts]; ys = [q.y for q in pts]; zs = [q.z for q in pts]
        faces.append({
            "obj": o.name, "mat": mat, "n": n, "pts": pts,
            "c": mw @ p.center, "area": p.area,
            "bb": (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)),
        })

grid = {}
CELL = 1.5
for idx, f in enumerate(faces):
    x0, x1, y0, y1, z0, z1 = f["bb"]
    for ix in range(math.floor(x0 / CELL), math.floor(x1 / CELL) + 1):
        for iy in range(math.floor(y0 / CELL), math.floor(y1 / CELL) + 1):
            for iz in range(math.floor(z0 / CELL), math.floor(z1 / CELL) + 1):
                grid.setdefault((ix, iy, iz), []).append(idx)

seen = set()
sat_diff = []
sat_same = []
for bucket in grid.values():
    nb = len(bucket)
    if nb < 2:
        continue
    for i in range(nb):
        ia = bucket[i]
        fa = faces[ia]
        ba = fa["bb"]
        for j in range(i + 1, nb):
            ib = bucket[j]
            key = (ia, ib) if ia < ib else (ib, ia)
            if key in seen:
                continue
            seen.add(key)
            fb = faces[ib]
            bb = fb["bb"]
            if ba[1] + 0.006 < bb[0] or bb[1] + 0.006 < ba[0]: continue
            if ba[3] + 0.006 < bb[2] or bb[3] + 0.006 < ba[2]: continue
            if ba[5] + 0.006 < bb[4] or bb[5] + 0.006 < ba[4]: continue
            if fa["n"].dot(fb["n"]) < 0.99:
                continue
            pd = abs(fa["n"].dot(fb["c"] - fa["c"]))
            if pd > 0.005:
                continue
            if abs(fa["c"].z) < 0.015 and abs(fb["c"].z) < 0.015 and abs(fa["n"].z) > 0.9:
                continue
            u, v = basis_from_n(fa["n"])
            pa = [(q.dot(u), q.dot(v)) for q in fa["pts"]]
            pb = [(q.dot(u), q.dot(v)) for q in fb["pts"]]
            if poly_area_2d(pa) < 0: pa.reverse()
            if poly_area_2d(pb) < 0: pb.reverse()
            inter = clip_poly_2d(pa, pb)
            area = abs(poly_area_2d(inter))
            if area >= 0.005:
                uvp = w_to_uv(fa["c"])
                rec = {
                    "a": f"{fa['obj']}:{fa['mat']}",
                    "b": f"{fb['obj']}:{fb['mat']}",
                    "plane_dist_mm": round(pd * 1000.0, 3),
                    "area_m2": round(area, 4),
                    "uvz": [round(uvp[0], 2), round(uvp[1], 2), round(uvp[2], 2)],
                }
                if fa["mat"] != fb["mat"]:
                    sat_diff.append(rec)
                else:
                    sat_same.append(rec)

# Independent 4-quadrant exterior glazing blockage raycast (only real main panes area > 0.08 m^2, exclude lamp glass)
depsgraph = bpy.context.evaluated_depsgraph_get()
bldg_center = uvz(11.0, 10.5, 0.0)
glazing_checked = 0
blocked_glazing = []
for f in faces:
    if f["mat"] != "ISGL_Glass":
        continue
    if abs(f["n"].z) > 0.5 or f["area"] < 0.08:
        continue
    glazing_checked += 1
    pts = f["pts"]
    c = f["c"]
    to_center = Vector((bldg_center.x - c.x, bldg_center.y - c.y, 0.0))
    inward = f["n"] if f["n"].dot(to_center) > 0 else -f["n"]
    sample_pts = [c.lerp(pts[k % len(pts)], 0.35) for k in range(4)]
    hits = 0
    hit_info = None
    for sp in sample_pts:
        orig = sp + inward * 0.025
        ok, loc, norm, poly_idx, hit_obj, _ = sc.ray_cast(depsgraph, orig, inward, distance=0.45)
        if ok and hit_obj:
            hmat = hit_obj.data.materials[hit_obj.data.polygons[poly_idx].material_index].name if (hit_obj.type == "MESH" and hit_obj.data.polygons[poly_idx].material_index < len(hit_obj.data.materials) and hit_obj.data.materials[hit_obj.data.polygons[poly_idx].material_index]) else "NONE"
            if "glass" not in hmat.lower():
                hits += 1
                if hit_info is None:
                    hit_info = (f"{hit_obj.name}:{hmat}", round((loc - sp).length, 3))
    if hits >= 3:
        uvp = w_to_uv(c)
        blocked_glazing.append({
            "obj": f["obj"], "mat": f["mat"],
            "uvz": [round(uvp[0], 2), round(uvp[1], 2), round(uvp[2], 2)],
            "hits": hits, "blocker": hit_info[0], "dist_m": hit_info[1],
        })

geom = {
    "asset_path": BLEND_REL,
    "asset_sha256": sha256,
    "scene_name": sc.name,
    "expected_collection": exp_col,
    "collection_found": col is not None,
    "object_count": len(col_objs),
    "mesh_count": len(meshes),
    "light_count": len(lights),
    "empty_count": len(empties),
    "camera_count": len(cams),
    "bad_visible_lights": bad_lights,
    "leaked_objects": leaked,
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_world_m": {
        "x": [round(bmin.x, 4), round(bmax.x, 4)],
        "y": [round(bmin.y, 4), round(bmax.y, 4)],
        "z": [round(bmin.z, 4), round(bmax.z, 4)],
    },
    "packed_images": sorted(packed_imgs),
    "unpacked_external_images": unpacked_imgs,
    "external_libraries": ext_libs,
    "external_fonts": ext_fonts,
    "sat_diff_material_total": len(sat_diff),
    "sat_diff_samples": sat_diff[:25],
    "sat_same_material_total": len(sat_same),
    "sat_same_samples": sat_same[:15],
    "glazing_checked": glazing_checked,
    "blocked_glazing_count": len(blocked_glazing),
    "blocked_glazing_samples": blocked_glazing[:25],
}

geom_path = os.path.join(OUT_DIR, "geometry_inspection.json")
with open(geom_path, "w", encoding="utf-8") as f:
    json.dump(geom, f, indent=2)

print(f"ISGL_R02 SHA256: {sha256}", flush=True)
print(f"Objs={len(col_objs)} Meshes={len(meshes)} Lights={len(lights)} BadLights={len(bad_lights)} Leaked={len(leaked)}", flush=True)
print(f"SAT diff={len(sat_diff)} same={len(sat_same)} | Glazing blocked={len(blocked_glazing)}/{glazing_checked}", flush=True)

# --- INDEPENDENT CYCLES RENDERS ---
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.use_denoising = True
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.05
sc.cycles.use_light_tree = False
sc.cycles.max_bounces = 5
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 4
sc.cycles.transparent_max_bounces = 4
sc.render.resolution_x = 840
sc.render.resolution_y = 540
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "None"

cam_data = bpy.data.cameras.new("VerCam")
cam_obj = bpy.data.objects.new("VerCam", cam_data)
sc.collection.objects.link(cam_obj)
sc.camera = cam_obj

bm = bmesh.new()
bm.faces.new([bm.verts.new(uvz(u, v, -0.006)) for u, v in [(-80, -80), (100, -80), (100, 100), (-80, 100)]])
gme = bpy.data.meshes.new("VerGround")
bm.to_mesh(gme); bm.free()
gnd = bpy.data.objects.new("VerGround", gme)
sc.collection.objects.link(gnd)
gm = bpy.data.materials.new("VerLawn"); gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.16, 0.13, 1.0)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
gnd.data.materials.append(gm)

w = bpy.data.worlds.new("VerSky")
sc.world = w
w.use_nodes = True
wn = w.node_tree.nodes; wl = w.node_tree.links; wn.clear()
wout = wn.new("ShaderNodeOutputWorld")
bg = wn.new("ShaderNodeBackground")
sky = wn.new("ShaderNodeTexSky")
sky.sky_type = "MULTIPLE_SCATTERING"
sky.sun_disc = True
sky.sun_elevation = math.radians(40.0)
sky.sun_rotation = math.radians(220.0)
bg.inputs["Strength"].default_value = 0.16
wl.new(sky.outputs["Color"], bg.inputs["Color"])
wl.new(bg.outputs["Background"], wout.inputs["Surface"])

def render_view(name, pos, tgt, lens=28.0, samples=14, exp=0.0, bg_str=0.16):
    bg.inputs["Strength"].default_value = bg_str
    sc.cycles.samples = samples
    sc.view_settings.exposure = exp
    cam_obj.location = pos
    cam_data.lens = lens
    cam_data.clip_start = 0.08; cam_data.clip_end = 400.0
    cam_obj.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(os.path.abspath(RENDER_DIR), f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {name}", flush=True)

# 4 Independent Neutral-Daylight Exterior Views
render_view("ext_01_south_front_shrubs", uvz( 10.5, -18.0, 2.6), uvz(10.5,  1.0, 3.8), 30.0, 14, 0.0, 0.16)
render_view("ext_02_west_russell_clear", uvz(-15.5,   9.5, 2.5), uvz( 0.5,  9.5, 3.4), 30.0, 14, 0.0, 0.16)
render_view("ext_03_se_east_doors",      uvz( 34.0, -10.0, 3.0), uvz(17.5, 11.0, 4.5), 30.0, 14, 0.0, 0.16)
render_view("ext_04_sw_gazebo_hero",     uvz( -8.5,  -8.5, 2.2), uvz( 2.0,  2.0, 2.8), 32.0, 14, 0.0, 0.16)

# 6 Independent Interior Probes verifying EVERY r01 fix!
render_view("probe_01_L1_foyer_sw_corner",   uvz( 5.0,  8.8, 1.55), uvz( 1.2,  3.8, 1.30), 20.0, 16, 0.25, 0.14)
render_view("probe_02_L1_prayer_beams_saff", uvz(16.0, 13.5, 1.65), uvz( 9.0,  3.5, 1.80), 21.0, 16, 0.25, 0.14)
render_view("probe_03_L1_wudu_trough",       uvz( 5.4, 11.4, 1.50), uvz( 1.0, 13.8, 0.85), 20.0, 16, 0.25, 0.14)
render_view("probe_04_L1_restroom_annex",    uvz( 1.15,17.85,1.55), uvz( 5.2, 16.5, 1.15), 20.0, 16, 0.25, 0.14)
render_view("probe_05_L2_imam_office",       uvz( 8.2, 15.2, 5.10), uvz( 8.2, 20.4, 4.85), 20.0, 16, 0.25, 0.14)
render_view("probe_06_L2_mashrabiya_gallery",uvz(14.8, 11.5, 5.15), uvz( 9.2,  6.5, 4.95), 21.0, 16, 0.25, 0.14)

print("ISGL_R02_VERIFY_DONE", flush=True)
