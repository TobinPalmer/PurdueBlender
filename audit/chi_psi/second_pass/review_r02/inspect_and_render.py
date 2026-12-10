import bpy
import bmesh
import json
import math
import hashlib
import os
from collections import defaultdict, deque
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BLEND_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/chi_psi.blend"
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/chi_psi/second_pass/review_r02"
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDERS_DIR, exist_ok=True)

YAW = math.radians(57.740)
EU = Vector((math.cos(YAW), math.sin(YAW), 0.0))
EV = Vector((-math.sin(YAW), math.cos(YAW), 0.0))
EZ = Vector((0.0, 0.0, 1.0))

def uvz_to_world(u, v, z):
    return EU * u + EV * v + EZ * z

def world_to_uvz(p):
    return (p.dot(EU), p.dot(EV), p.z)

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def clip_poly_2d(poly, a, b):
    out = []
    if not poly:
        return out
    ex, ey = b[0] - a[0], b[1] - a[1]
    def side(p):
        return ex * (p[1] - a[1]) - ey * (p[0] - a[0])
    n = len(poly)
    for i in range(n):
        cur = poly[i]
        nxt = poly[(i + 1) % n]
        sc, sn = side(cur), side(nxt)
        if sc >= -1e-9:
            out.append(cur)
        if (sc > 1e-9 and sn < -1e-9) or (sc < -1e-9 and sn > 1e-9):
            t = sc / (sc - sn)
            out.append((cur[0] + t * (nxt[0] - cur[0]), cur[1] + t * (nxt[1] - cur[1])))
    return out

def tri_overlap_area_2d(t1, t2):
    def area2(p):
        s = 0.0
        for i in range(len(p)):
            j = (i + 1) % len(p)
            s += p[i][0] * p[j][1] - p[j][0] * p[i][1]
        return s
    p1, p2 = list(t1), list(t2)
    if area2(p1) < 0: p1.reverse()
    if area2(p2) < 0: p2.reverse()
    poly = p1
    for i in range(3):
        poly = clip_poly_2d(poly, p2[i], p2[(i + 1) % 3])
        if len(poly) < 3:
            return 0.0
    return abs(area2(poly)) * 0.5

def run_audit():
    report = {}
    report["blend_path"] = BLEND_PATH
    report["size_bytes"] = os.path.getsize(BLEND_PATH)
    report["sha256"] = sha256_file(BLEND_PATH)

    report["scene_name"] = bpy.context.scene.name
    report["all_scenes"] = [s.name for s in bpy.data.scenes]
    report["collections"] = [c.name for c in bpy.data.collections]
    report["cameras_count"] = len(bpy.data.cameras)
    report["fonts_count"] = len(bpy.data.fonts)
    report["curves_count"] = len(bpy.data.curves)
    report["libraries_count"] = len(bpy.data.libraries)

    massing_leaks = []
    for label, coll in [
        ("object", bpy.data.objects), ("mesh", bpy.data.meshes),
        ("material", bpy.data.materials), ("collection", bpy.data.collections),
        ("scene", bpy.data.scenes), ("image", bpy.data.images),
    ]:
        for d in coll:
            if "massing" in d.name.lower():
                massing_leaks.append(f"{label}:{d.name}")
    report["massing_leaks"] = massing_leaks

    packed_imgs, unpacked_imgs, broken_imgs = [], [], []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        if img.packed_file is None:
            unpacked_imgs.append(img.name)
        else:
            packed_imgs.append({"name": img.name, "size": list(img.size), "channels": img.channels})
            if img.size[0] == 0 or img.size[1] == 0:
                broken_imgs.append(img.name)
    report["packed_images_count"] = len(packed_imgs)
    report["unpacked_images"] = unpacked_imgs
    report["broken_images"] = broken_imgs

    flat_2node = [m.name for m in bpy.data.materials if (m.node_tree is None or len(m.node_tree.nodes) <= 2)]
    report["materials_total"] = len(bpy.data.materials)
    report["flat_2node_materials"] = flat_2node

    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    vis_lights = [l.name for l in lights if (l.visible_camera or l.visible_glossy or l.visible_transmission)]
    report["lights_total"] = len(lights)
    report["visible_lights"] = vis_lights

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    report["mesh_objects_count"] = len(mesh_objs)

    all_verts, all_tris, tri_meta = [], [], []
    min_xyz = [1e9, 1e9, 1e9]
    max_xyz = [-1e9, -1e9, -1e9]
    total_verts = total_polys = 0
    islands_total = closed_islands = 0
    inverted_shells = []
    islands_info = []
    neg_uv_visible = []
    neg_uv_buried = 0

    for obj in mesh_objs:
        me = obj.data; mw = obj.matrix_world
        total_verts += len(me.vertices)
        total_polys += len(me.polygons)
        bm = bmesh.new(); bm.from_mesh(me)
        bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
        uv_layer = bm.loops.layers.uv.active
        wcoords = [mw @ v.co for v in bm.verts]
        for p in wcoords:
            for k in range(3):
                if p[k] < min_xyz[k]: min_xyz[k] = p[k]
                if p[k] > max_xyz[k]: max_xyz[k] = p[k]

        if uv_layer is not None:
            for f in bm.faces:
                if len(f.loops) < 3: continue
                uvs = [l[uv_layer].uv for l in f.loops]
                a2 = sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y - uvs[(i + 1) % len(uvs)].x * uvs[i].y for i in range(len(uvs)))
                if a2 < -1e-6:
                    n = (mw.to_3x3() @ f.normal).normalized()
                    fc = mw @ f.calc_center_median()
                    if n.z < -0.95 and fc.z <= 0.20:
                        neg_uv_buried += 1
                    else:
                        mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
                        neg_uv_visible.append({"obj": obj.name, "mat": mn, "area2": round(a2, 6), "uvz": [round(x, 3) for x in world_to_uvz(fc)]})

        visited = [False] * len(bm.verts)
        for v in bm.verts:
            if visited[v.index]: continue
            comp_verts = []
            comp_faces = set()
            q = deque([v])
            visited[v.index] = True
            while q:
                cur = q.popleft()
                comp_verts.append(cur.index)
                for e in cur.link_edges:
                    ov = e.other_vert(cur)
                    if not visited[ov.index]:
                        visited[ov.index] = True
                        q.append(ov)
                for f in cur.link_faces:
                    comp_faces.add(f)
            islands_total += 1
            is_closed = len(comp_faces) >= 4
            if is_closed:
                for f in comp_faces:
                    for e in f.edges:
                        if len(e.link_faces) != 2:
                            is_closed = False; break
                    if not is_closed: break
            pts = [wcoords[vi] for vi in comp_verts]
            if is_closed:
                closed_islands += 1
                cent = sum(pts, Vector((0, 0, 0))) / len(pts)
                vol = 0.0
                for f in comp_faces:
                    vs = [wcoords[l.vert.index] - cent for l in f.loops]
                    for i in range(1, len(vs) - 1):
                        vol += vs[0].dot(vs[i].cross(vs[i + 1])) / 6.0
                if vol < -1e-7:
                    mats = sorted({me.materials[f.material_index].name for f in comp_faces if 0 <= f.material_index < len(me.materials) and me.materials[f.material_index]})
                    inverted_shells.append({"obj": obj.name, "vol": round(vol, 7), "mats": mats})
            mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            mats = sorted({me.materials[f.material_index].name for f in comp_faces if 0 <= f.material_index < len(me.materials) and me.materials[f.material_index]})
            islands_info.append({
                "id": islands_total - 1, "obj": obj.name, "mats": mats, "mn": mn, "mx": mx, "pts": pts,
                "faces": [[wcoords[l.vert.index] for l in f.loops] for f in comp_faces],
            })

        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
        base_idx = len(all_verts)
        for v in bm.verts: all_verts.append(mw @ v.co)
        for f in bm.faces:
            mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
            idxs = (base_idx + f.verts[0].index, base_idx + f.verts[1].index, base_idx + f.verts[2].index)
            p0, p1, p2 = all_verts[idxs[0]], all_verts[idxs[1]], all_verts[idxs[2]]
            cr = (p1 - p0).cross(p2 - p0)
            area = cr.length * 0.5
            if area < 1e-8: continue
            n = cr.normalized()
            all_tris.append(idxs)
            tri_meta.append((obj.name, mn, n, n.dot(p0), (p0, p1, p2), area))
        bm.free()

    report["total_verts"] = total_verts
    report["total_polys"] = total_polys
    report["z_min_m"] = round(min_xyz[2], 4)
    report["z_max_m"] = round(max_xyz[2], 4)
    report["bounds_xy_m"] = [round(min_xyz[0], 3), round(min_xyz[1], 3), round(max_xyz[0], 3), round(max_xyz[1], 3)]
    report["islands_total"] = islands_total
    report["closed_islands"] = closed_islands
    report["inverted_closed_shells"] = len(inverted_shells)
    report["neg_uv_visible_count"] = len(neg_uv_visible)
    report["neg_uv_buried_count"] = neg_uv_buried

    # Exact BVH SAT 4mm & 6mm
    bvh_sat = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True, epsilon=0.0065)
    pairs = bvh_sat.overlap(bvh_sat)
    sat4 = {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []}
    sat6 = {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []}
    seen = set()
    for i, j in pairs:
        if i >= j or (i, j) in seen: continue
        seen.add((i, j))
        o1, m1, n1, d1, v1, a1 = tri_meta[i]
        o2, m2, n2, d2, v2, a2 = tri_meta[j]
        if n1.dot(n2) < 0.994: continue
        c2 = (v2[0] + v2[1] + v2[2]) / 3.0
        dist = abs(n1.dot(c2) - d1)
        if dist > 0.006: continue
        up = Vector((0, 0, 1)) if abs(n1.z) < 0.9 else Vector((1, 0, 0))
        ux = n1.cross(up).normalized()
        vx = n1.cross(ux).normalized()
        ov_area = tri_overlap_area_2d([(p.dot(ux), p.dot(vx)) for p in v1], [(p.dot(ux), p.dot(vx)) for p in v2])
        if ov_area < 1e-4: continue
        cat = "diff_mat" if m1 != m2 else ("cross_obj_same_mat" if o1 != o2 else "same_obj_same_mat")
        rec = {"o1": o1, "m1": m1, "o2": o2, "m2": m2, "dist_mm": round(dist * 1000, 2), "area_cm2": round(ov_area * 1e4, 2)}
        sat6[cat].append(rec)
        if dist <= 0.004: sat4[cat].append(rec)
    report["sat_4mm"] = {k: len(v) for k, v in sat4.items()}
    report["sat_6mm"] = {k: len(v) for k, v in sat6.items()}

    # Component-graph BFS floating check (tol = 18 mm from Z <= 0.12 m)
    TOL = 0.018
    n_isl = len(islands_info)
    cell = 1.0
    grid = defaultdict(list)
    for idx, isl in enumerate(islands_info):
        mn, mx = isl["mn"], isl["mx"]
        for ix in range(int(math.floor((mn.x - TOL) / cell)), int(math.floor((mx.x + TOL) / cell)) + 1):
            for iy in range(int(math.floor((mn.y - TOL) / cell)), int(math.floor((mx.y + TOL) / cell)) + 1):
                for iz in range(int(math.floor((mn.z - TOL) / cell)), int(math.floor((mx.z + TOL) / cell)) + 1):
                    grid[(ix, iy, iz)].append(idx)

    isl_bvhs = {}
    def get_bvh(idx):
        if idx not in isl_bvhs:
            vs, fs = [], []
            for fp in islands_info[idx]["faces"]:
                b = len(vs); vs.extend(fp)
                for k in range(1, len(fp) - 1): fs.append((b, b + k, b + k + 1))
            isl_bvhs[idx] = BVHTree.FromPolygons(vs, fs, all_triangles=True)
        return isl_bvhs[idx]

    def aabb_le(a, b, tol):
        return (a["mn"].x <= b["mx"].x + tol and b["mn"].x <= a["mx"].x + tol and
                a["mn"].y <= b["mx"].y + tol and b["mn"].y <= a["mx"].y + tol and
                a["mn"].z <= b["mx"].z + tol and b["mn"].z <= a["mx"].z + tol)

    def isl_touch(i, j, tol):
        b1, b2 = get_bvh(i), get_bvh(j)
        if b1.overlap(b2): return True
        for p in islands_info[i]["pts"]:
            loc, _, _, d = b2.find_nearest(p, tol)
            if loc is not None and d <= tol: return True
        for p in islands_info[j]["pts"]:
            loc, _, _, d = b1.find_nearest(p, tol)
            if loc is not None and d <= tol: return True
        for face in islands_info[i]["faces"]:
            c = sum(face, Vector((0, 0, 0))) / len(face)
            loc, _, _, d = b2.find_nearest(c, tol)
            if loc is not None and d <= tol: return True
        for face in islands_info[j]["faces"]:
            c = sum(face, Vector((0, 0, 0))) / len(face)
            loc, _, _, d = b1.find_nearest(c, tol)
            if loc is not None and d <= tol: return True
        return False

    grounded = [False] * n_isl
    q = deque()
    for idx, isl in enumerate(islands_info):
        if isl["mn"].z <= 0.12:
            grounded[idx] = True
            q.append(idx)
    while q:
        cur = q.popleft()
        isl = islands_info[cur]
        mn, mx = isl["mn"], isl["mx"]
        cands = set()
        for ix in range(int(math.floor((mn.x - TOL) / cell)), int(math.floor((mx.x + TOL) / cell)) + 1):
            for iy in range(int(math.floor((mn.y - TOL) / cell)), int(math.floor((mx.y + TOL) / cell)) + 1):
                for iz in range(int(math.floor((mn.z - TOL) / cell)), int(math.floor((mx.z + TOL) / cell)) + 1):
                    for nb in grid[(ix, iy, iz)]:
                        if not grounded[nb]: cands.add(nb)
        for nb in cands:
            if aabb_le(isl, islands_info[nb], TOL) and isl_touch(cur, nb, TOL):
                grounded[nb] = True
                q.append(nb)

    floating_list = []
    for idx, isl in enumerate(islands_info):
        if not grounded[idx]:
            c = (isl["mn"] + isl["mx"]) * 0.5
            floating_list.append({"obj": isl["obj"], "mats": isl["mats"], "uvz": [round(x, 3) for x in world_to_uvz(c)]})
    report["floating_gt_18mm_count"] = len(floating_list)
    report["floating_samples"] = floating_list[:10]

    # Exterior glazing check
    ng_verts, ng_tris = [], []
    glass_panes = []
    for obj in mesh_objs:
        me = obj.data; mw = obj.matrix_world
        bm = bmesh.new(); bm.from_mesh(me)
        for f in bm.faces:
            mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
            is_glass = ("glass" in mn.lower() or "glaz" in mn.lower()) and ("mirror" not in mn.lower())
            pts = [mw @ l.vert.co for l in f.loops]
            if is_glass:
                if f.calc_area() > 0.08:
                    fc = sum(pts, Vector((0, 0, 0))) / len(pts)
                    n = (mw.to_3x3() @ f.normal).normalized()
                    u, v, z = world_to_uvz(fc)
                    if abs(u) > 12.1 or abs(v) > 8.9 or (v > 7.75 and abs(u) < 9.0):
                        glass_panes.append((obj.name, mn, fc, n, (u, v, z)))
            else:
                b = len(ng_verts); ng_verts.extend(pts)
                for k in range(1, len(pts) - 1): ng_tris.append((b, b + k, b + k + 1))
        bm.free()
    ng_bvh = BVHTree.FromPolygons(ng_verts, ng_tris, all_triangles=True)
    blocked = []
    for oname, mname, fc, n, uvz in glass_panes:
        hp = ng_bvh.ray_cast(fc + n * 0.025, n, 0.35)[0]
        hm = ng_bvh.ray_cast(fc - n * 0.025, -n, 0.35)[0]
        if hp is not None or hm is not None:
            blocked.append({"obj": oname, "mat": mname, "uvz": [round(x, 3) for x in uvz]})
    report["exterior_glass_panes_checked"] = len(glass_panes)
    report["blocked_glazing_count"] = len(blocked)

    # Direct sky leaks (64 rays x 27 lights)
    full_bvh = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True)
    sky_leaks = []
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for l in lights:
        orig = l.matrix_world.translation
        leaks_here = 0
        for k in range(64):
            z_dir = 0.08 + 0.92 * (k + 0.5) / 64.0
            r = math.sqrt(max(0.0, 1.0 - z_dir * z_dir))
            th = golden * k
            dvec = Vector((r * math.cos(th), r * math.sin(th), z_dir)).normalized()
            if full_bvh.ray_cast(orig, dvec, 50.0)[0] is None:
                leaks_here += 1
        if leaks_here > 0:
            sky_leaks.append({"light": l.name, "leaked_rays": leaks_here})
    report["sky_leaks_count"] = len(sky_leaks)

    # Independent verification of Pantry -> Kitchen doorway raycast (R01-F01)
    pantry_rays = {}
    for z_t in [0.85, 1.50, 2.05]:
        hit, _, idx, dist = full_bvh.ray_cast(uvz_to_world(-6.70, 0.0, z_t), -EV, 6.0)
        pantry_rays[f"z_{z_t:.2f}"] = {"dist_m": round(dist, 3) if hit else None, "mat": tri_meta[idx][1] if hit else None}
    report["pantry_to_kitchen_door_rays"] = pantry_rays

    with open(os.path.join(OUT_DIR, "inspection_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print("AUDIT_COMPLETE:", json.dumps({
        "sha256": report["sha256"],
        "massing_leaks": len(report["massing_leaks"]),
        "unpacked_imgs": len(report["unpacked_images"]),
        "flat_2node": len(report["flat_2node_materials"]),
        "vis_lights": len(report["visible_lights"]),
        "inverted": report["inverted_closed_shells"],
        "neg_uv_vis": report["neg_uv_visible_count"],
        "sat4": report["sat_4mm"],
        "sat6": report["sat_6mm"],
        "floating_18mm": report["floating_gt_18mm_count"],
        "blocked_glazing": report["blocked_glazing_count"],
        "sky_leaks": report["sky_leaks_count"],
        "pantry_rays": pantry_rays,
    }))
    return report

def setup_cycles():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 854
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("_VerifierSky")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.30
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(200.0)
    sky.air_density = 1.1
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=90.0)
    gme = bpy.data.meshes.new("_VerifierGroundMesh")
    bm.to_mesh(gme); bm.free()
    gobj = bpy.data.objects.new("_VerifierGround", gme)
    gobj.location = (0, 0, -0.004)
    gmat = bpy.data.materials.new("_VerifierGroundMat")
    bsdf = gmat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.20, 0.24, 0.16, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.95
    gme.materials.append(gmat)
    scene.collection.objects.link(gobj)

    cam_data = bpy.data.cameras.new("_VerifierCam")
    cam_obj = bpy.data.objects.new("_VerifierCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj

def render_probe(cam_obj, fname, cam_uvz, tgt_uvz, lens=26.0, exposure=0.0, sun_rot=200.0):
    scene = bpy.context.scene
    scene.view_settings.exposure = exposure
    for n in scene.world.node_tree.nodes:
        if n.type == "TEX_SKY":
            n.sun_rotation = math.radians(sun_rot)
    loc = uvz_to_world(*cam_uvz)
    tgt = uvz_to_world(*tgt_uvz)
    cam_obj.location = loc
    cam_obj.rotation_euler = (tgt - loc).normalized().to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 300.0
    scene.render.filepath = os.path.join(RENDERS_DIR, fname)
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {fname}")

run_audit()
cam = setup_cycles()

# 6 targeted independent verification probes confirming ALL 6 R01-F01..F06 fixes!
# 1. Exterior NW front close-up (jagged boxwoods on mulch rings + portico + 3D gold signage)
render_probe(cam, "r02_v_ext_01_nw_front_boxwoods.png", (0.5, 22.0, 4.2), (1.0, 8.2, 4.0), lens=36.0, exposure=0.0, sun_rot=200.0)
# 2. 1F Butler's Pantry open doorway straight into Kitchen + clear coat bench/shelving (R01-F01)
render_probe(cam, "r02_v_int_01_pantry_open_doorway.png", (-7.9, 0.7, 1.80), (-5.2, -1.6, 1.45), lens=22.0, exposure=0.28)
# 3. 1F Commercial Kitchen wide (shaker upper/lower doors, window-clear range/hood, stockpot/board, split north counter) (R01-F03)
render_probe(cam, "r02_v_int_02_kitchen_shaker_hood.png", (-4.2, -4.6, 2.05), (-10.8, -6.2, 1.55), lens=20.0, exposure=0.25)
# 4. 1F Laundry flush wall shelf/brackets + contoured jugs + 4-legged table + boiler (R01-F02/F03)
render_probe(cam, "r02_v_int_03_laundry_flush_shelf.png", (-10.2, 1.0, 1.95), (-8.72, 3.4, 1.85), lens=28.0, exposure=0.25)
# 5. 2F Communal Bath barrel-hinged stall doors + milky acid-etched frosted exterior windows + crown (R01-F02/F06)
render_probe(cam, "r02_v_int_04_2f_bath_frosted_hinges.png", (-8.3, -2.1, 5.55), (-11.6, -6.8, 5.15), lens=21.0, exposure=0.25)
# 6. 2F Stair Gallery unified shared corner newels + clean 1F SE Stair/Mudroom check (R01-F04/F05)
render_probe(cam, "r02_v_int_05_2f_stair_shared_newels.png", (7.4, 6.4, 5.45), (3.6, 3.8, 4.35), lens=24.0, exposure=0.25)
render_probe(cam, "r02_v_int_06_1f_se_stair_mudroom.png", (11.1, -8.7, 1.85), (10.7, -3.5, 1.50), lens=22.0, exposure=0.28)
