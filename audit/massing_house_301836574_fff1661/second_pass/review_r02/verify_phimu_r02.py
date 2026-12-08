import bpy, bmesh, os, json, math, hashlib
from mathutils import Vector

BLEND_REL = "modular/buildings/massing_house_301836574_fff1661.blend"
OUT_DIR = "audit/massing_house_301836574_fff1661/second_pass/review_r02"
RENDER_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDER_DIR, exist_ok=True)

with open(BLEND_REL, "rb") as f:
    sha256 = hashlib.sha256(f.read()).hexdigest()

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_REL))
sc = bpy.context.scene

exp_col = "Asset_massing_house_301836574_fff1661"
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

# Bounds + geometry stats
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

# Exact 2D Sutherland-Hodgman clipping SAT check (same-facing <= 5.0 mm, area >= 0.005 m^2)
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
            "c": mw @ p.center, "d": n.dot(pts[0]), "area": p.area,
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
            u, v = basis_from_n(fa["n"])
            pa = [(q.dot(u), q.dot(v)) for q in fa["pts"]]
            pb = [(q.dot(u), q.dot(v)) for q in fb["pts"]]
            if poly_area_2d(pa) < 0: pa.reverse()
            if poly_area_2d(pb) < 0: pb.reverse()
            inter = clip_poly_2d(pa, pb)
            area = abs(poly_area_2d(inter))
            if area >= 0.005:
                rec = {
                    "a": f"{fa['obj']}:{fa['mat']}",
                    "b": f"{fb['obj']}:{fb['mat']}",
                    "plane_dist_mm": round(pd * 1000.0, 3),
                    "area_m2": round(area, 4),
                    "center": [round(fa["c"].x, 3), round(fa["c"].y, 3), round(fa["c"].z, 3)],
                }
                if fa["mat"] != fb["mat"]:
                    sat_diff.append(rec)
                else:
                    sat_same.append(rec)

# Independent 4-quadrant exterior glazing blockage raycast (checking 0.015..0.50 m INWARD behind glass)
depsgraph = bpy.context.evaluated_depsgraph_get()
OX, OY = -390.0, -95.0
THETA = math.radians(0.559019)
CT, ST = math.cos(THETA), math.sin(THETA)
def w_to_uv(p):
    dx, dy = p.x - OX, p.y - OY
    return (dx * CT + dy * ST, -dx * ST + dy * CT, p.z)

glazing_checked = 0
blocked_glazing = []
for f in faces:
    if "glass" not in f["mat"].lower():
        continue
    if "shower" in f["obj"].lower() or "lamp" in f["mat"].lower() or "emerald" in f["mat"].lower():
        continue
    if abs(f["n"].z) > 0.5 or f["area"] < 0.05:
        continue
    glazing_checked += 1
    pts = f["pts"]
    c = f["c"]
    to_center = Vector((OX - c.x, OY - c.y, 0.0))
    inward = f["n"] if f["n"].dot(to_center) > 0 else -f["n"]
    sample_pts = [c.lerp(pts[k % len(pts)], 0.40) for k in range(4)]
    hits = 0
    hit_info = None
    for sp in sample_pts:
        orig = sp + inward * 0.015
        ok, loc, norm, poly_idx, hit_obj, _ = sc.ray_cast(depsgraph, orig, inward, distance=0.45)
        if ok and hit_obj:
            hmat = hit_obj.data.materials[hit_obj.data.polygons[poly_idx].material_index].name if (hit_obj.type == "MESH" and hit_obj.data.polygons[poly_idx].material_index < len(hit_obj.data.materials) and hit_obj.data.materials[hit_obj.data.polygons[poly_idx].material_index]) else "NONE"
            if "glass" not in hmat.lower():
                hits += 1
                if hit_info is None:
                    hit_info = (f"{hit_obj.name}:{hmat}", round((loc - sp).length, 3))
    if hits >= 3:
        uvz_p = w_to_uv(c)
        blocked_glazing.append({
            "obj": f["obj"], "mat": f["mat"],
            "uvz": [round(uvz_p[0], 2), round(uvz_p[1], 2), round(uvz_p[2], 2)],
            "hits": hits, "blocker": hit_info[0], "dist_m": hit_info[1],
        })

# Check Dining Hall structural piers vs dining tables bounding boxes in uv space
dining_overlap_check = []
for f in faces:
    uvp = w_to_uv(f["c"])
    if -11.5 <= uvp[0] <= -6.0 and -21.0 <= uvp[1] <= -6.0 and 0.6 <= uvp[2] <= 0.9:
        if "furn" in f["obj"].lower() and abs(f["n"].z) > 0.9:
            xs = [w_to_uv(q)[0] for q in f["pts"]]
            ys = [w_to_uv(q)[1] for q in f["pts"]]
            if (max(xs) - min(xs)) > 1.2 or (max(ys) - min(ys)) > 1.2:
                dining_overlap_check.append({
                    "obj": f["obj"], "mat": f["mat"],
                    "u_range": [round(min(xs), 3), round(max(xs), 3)],
                    "v_range": [round(min(ys), 3), round(max(ys), 3)],
                    "z": round(uvp[2], 3),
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
    "blocked_glazing_samples": blocked_glazing[:30],
    "dining_table_uv_bounds": dining_overlap_check[:15],
}

geom_path = os.path.join(OUT_DIR, "geometry_inspection.json")
with open(geom_path, "w", encoding="utf-8") as f:
    json.dump(geom, f, indent=2)

print(f"PHIMU_R02 SHA256: {sha256}", flush=True)
print(f"Objs={len(col_objs)} Meshes={len(meshes)} Lights={len(lights)} BadLights={len(bad_lights)} Leaked={len(leaked)}", flush=True)
print(f"SAT diff={len(sat_diff)} same={len(sat_same)} | Glazing blocked={len(blocked_glazing)}/{glazing_checked}", flush=True)
print(f"Dining table tops found: {len(dining_overlap_check)}", flush=True)

# --- INDEPENDENT CYCLES RENDERS (neutral daylight exterior + targeted interior probes) ---
def uvz(u, v, z):
    return Vector((OX + u * CT - v * ST, OY + u * ST + v * CT, z))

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
bm.faces.new([bm.verts.new(uvz(u, v, -0.01)) for u, v in [(-120, -120), (120, -120), (120, 120), (-120, 120)]])
gme = bpy.data.meshes.new("VerGround")
bm.to_mesh(gme); bm.free()
gnd = bpy.data.objects.new("VerGround", gme)
sc.collection.objects.link(gnd)
gm = bpy.data.materials.new("VerLawn"); gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.12, 0.20, 0.08, 1.0)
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
sky.sun_elevation = math.radians(36.0)
sky.sun_rotation = math.radians(135.0)
bg.inputs["Strength"].default_value = 0.16
wl.new(sky.outputs["Color"], bg.inputs["Color"])
wl.new(bg.outputs["Background"], wout.inputs["Surface"])

def render_view(name, pos, tgt, lens=28.0, samples=14, exp=0.0, bg_str=0.16):
    bg.inputs["Strength"].default_value = bg_str
    sc.cycles.samples = samples
    sc.view_settings.exposure = exp
    cam_obj.location = pos
    cam_data.lens = lens
    cam_data.clip_start = 0.1; cam_data.clip_end = 400.0
    cam_obj.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(os.path.abspath(RENDER_DIR), f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {name}", flush=True)

# 4 Independent Exterior Neutral-Daylight Views
render_view("ext_01_portico_and_east",  uvz( 24.0,  -8.2,  3.8), uvz( 5.0,  -8.2, 5.2), 30.0, 14, 0.0, 0.16)
render_view("ext_02_south_gable_close", uvz( -1.0, -35.0,  4.8), uvz(-1.0, -20.6, 5.5), 34.0, 14, 0.0, 0.16)
render_view("ext_03_west_and_nw_wing",  uvz(-32.0,  16.0,  4.5), uvz(-11.0,  9.0, 4.2), 30.0, 14, 0.0, 0.16)
render_view("ext_04_se_courtyard_door", uvz( 17.5,  -2.0,  2.5), uvz( 10.2,  7.5, 2.2), 32.0, 14, 0.0, 0.16)

# 6 Independent Interior Probes (100% Native Illumination — verifying all r01 fixes + Dining Hall pier check!)
render_view("probe_01_f1_dining_pier_check", uvz( -6.8, -19.2, 1.55), uvz( -8.8, -11.5, 1.05), 22.0, 16, 0.70, 0.12)
render_view("probe_02_f1_se_powder_room",    uvz(  5.6,   8.5, 1.65), uvz(  9.4,  10.8, 1.45), 21.0, 16, 0.70, 0.12)
render_view("probe_03_f1_ne_house_director", uvz(  5.8,  12.6, 1.65), uvz( 13.0,  18.2, 1.45), 21.0, 16, 0.70, 0.12)
render_view("probe_04_f2_ne_suite_ceiling",  uvz( 11.2,  14.2, 5.05), uvz( 13.8,  18.5, 5.15), 21.0, 16, 0.70, 0.12)
render_view("probe_05_f2_nw_bath_window",    uvz(-10.0,   9.5, 5.05), uvz(-12.2,  11.0, 5.00), 21.0, 16, 0.70, 0.12)
render_view("probe_06_f3_cold_dorm_south",   uvz( -1.35, -3.5, 8.05), uvz( -1.35,-20.2, 7.80), 21.0, 16, 0.70, 0.12)

print("PHIMU_R02_VERIFY_DONE", flush=True)
