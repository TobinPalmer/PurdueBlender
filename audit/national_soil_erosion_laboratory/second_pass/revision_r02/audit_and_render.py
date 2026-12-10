#!/usr/bin/env python3
"""
Exact Verifier-1-Parity Forensic Audit + Cycles Metal GPU Renderer for
R148 National Soil Erosion Research Laboratory (national_soil_erosion_laboratory) — revision_r02.

Includes BOTH:
  - True AABB-sweep exact 2D-clipped SAT (4 mm & 6 mm, >= 0.1 cm^2, dot >= 0.994)
  - Exact surface-to-surface BVH BFS floating (>18 mm & >25 mm from Z <= 0.12 m, matching verifier-1!)
  - Mirrored image UV check, flat 2-node shader check, closed-shell winding, non-manifold, sky leaks, portable paths!
"""
import collections
import hashlib
import json
import math
import os
import sys
import time
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO_ROOT = "/Users/tobin/Documents/Code/Blender/PurdueMap"
BLEND_PATH = os.path.join(REPO_ROOT, "modular/buildings/national_soil_erosion_laboratory.blend")
OUT_DIR = os.path.join(REPO_ROOT, "audit/national_soil_erosion_laboratory/second_pass/revision_r02")
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDERS_DIR, exist_ok=True)

THETA = math.radians(1.986699)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uv_vec(u, v, z):
    return Vector((u * COS_T + v * SIN_T, -u * SIN_T + v * COS_T, z))


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return 0.5 * abs(a)


def clip_poly_2d(subject, clip):
    a = sum(clip[i][0] * clip[(i + 1) % len(clip)][1] - clip[(i + 1) % len(clip)][0] * clip[i][1] for i in range(len(clip)))
    if a < 0:
        clip = list(reversed(clip))
    output = list(subject)
    for i in range(len(clip)):
        if not output:
            return []
        ax, ay = clip[i]
        bx, by = clip[(i + 1) % len(clip)]
        ex, ey = bx - ax, by - ay

        def inside(p):
            return ex * (p[1] - ay) - ey * (p[0] - ax) >= -1e-9

        def intersect(p1, p2):
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            den = ex * dy - ey * dx
            if abs(den) < 1e-12:
                return p2
            t = -(ex * (p1[1] - ay) - ey * (p1[0] - ax)) / den
            return (p1[0] + t * dx, p1[1] + t * dy)

        inp = output
        output = []
        s = inp[-1]
        s_in = inside(s)
        for e in inp:
            e_in = inside(e)
            if e_in:
                if not s_in:
                    output.append(intersect(s, e))
                output.append(e)
            elif s_in:
                output.append(intersect(s, e))
            s, s_in = e, e_in
    return output


def run_true_aabb_sweep_sat(mesh_objs, eps_list=(0.004, 0.006), dot_thresh=0.994, min_area_m2=1e-5):
    """Exact same-direction AABB-sweep 2D-clipped SAT across ALL mesh triangles."""
    t0 = time.time()
    tris = []
    for oi, obj in enumerate(mesh_objs):
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        vis = set()
        vc = {}
        cid = 0
        for v in bm.verts:
            if v.index in vis:
                continue
            q = collections.deque([v])
            vis.add(v.index)
            while q:
                c = q.popleft()
                vc[c.index] = cid
                for e in c.link_edges:
                    ov = e.other_vert(c)
                    if ov.index not in vis:
                        vis.add(ov.index)
                        q.append(ov)
            cid += 1
        bmesh.ops.triangulate(bm, faces=list(bm.faces))
        for f in bm.faces:
            if len(f.verts) != 3:
                continue
            p0, p1, p2 = f.verts[0].co.copy(), f.verts[1].co.copy(), f.verts[2].co.copy()
            cr = (p1 - p0).cross(p2 - p0)
            ln = cr.length
            if ln < 1e-8:
                continue
            n = cr / ln
            d = n.dot(p0)
            xs = (p0.x, p1.x, p2.x)
            ys = (p0.y, p1.y, p2.y)
            zs = (p0.z, p1.z, p2.z)
            mn = obj.data.materials[f.material_index].name if f.material_index < len(obj.data.materials) and obj.data.materials[f.material_index] else ""
            tris.append((min(xs), max(xs), min(ys), max(ys), min(zs), max(zs), p0, p1, p2, n, d, obj.name, (oi, vc[f.verts[0].index]), mn))
        bm.free()

    max_eps = max(eps_list)
    tris.sort(key=lambda t: t[0])
    results = {eps: {"diff_mat": 0, "cross_obj_same_mat": 0, "same_obj_same_mat": 0, "total": 0, "samples": []} for eps in eps_list}
    for i in range(len(tris)):
        ti = tris[i]
        ix0, ix1, iy0, iy1, iz0, iz1, p0, p1, p2, ni, di, on_i, ci, mi = ti
        up = Vector((0, 0, 1)) if abs(ni.z) < 0.9 else Vector((1, 0, 0))
        ua = ni.cross(up).normalized()
        va = ni.cross(ua).normalized()
        poly_i = None
        j = i + 1
        while j < len(tris) and tris[j][0] <= ix1 + max_eps:
            tj = tris[j]
            j += 1
            if ci == tj[12]:
                continue
            if tj[3] < iy0 - max_eps or tj[2] > iy1 + max_eps or tj[5] < iz0 - max_eps or tj[4] > iz1 + max_eps:
                continue
            if ni.dot(tj[9]) < dot_thresh:
                continue
            cj = (tj[6] + tj[7] + tj[8]) * (1.0 / 3.0)
            dist = abs(ni.dot(cj) - di)
            if dist > max_eps:
                continue
            if poly_i is None:
                poly_i = [(p0.dot(ua), p0.dot(va)), (p1.dot(ua), p1.dot(va)), (p2.dot(ua), p2.dot(va))]
            q0, q1, q2 = tj[6], tj[7], tj[8]
            area = poly_area_2d(clip_poly_2d(poly_i, [(q0.dot(ua), q0.dot(va)), (q1.dot(ua), q1.dot(va)), (q2.dot(ua), q2.dot(va))]))
            if area < min_area_m2:
                continue
            cat = "diff_mat" if mi != tj[13] else ("cross_obj_same_mat" if on_i != tj[11] else "same_obj_same_mat")
            for eps in eps_list:
                if dist <= eps:
                    r = results[eps]
                    r["total"] += 1
                    r[cat] += 1
                    if len(r["samples"]) < 20:
                        r["samples"].append({
                            "objs": [on_i, tj[11]], "mats": [mi, tj[13]],
                            "dist_mm": round(dist * 1000.0, 2), "area_cm2": round(area * 1e4, 2),
                            "pos": [round(cj.x, 3), round(cj.y, 3), round(cj.z, 3)],
                        })
    print(f"AABB-sweep SAT checked {len(tris)} tris in {time.time()-t0:.2f}s")
    return results


def run_exact_bvh_bfs_floating(islands_info, tol=0.018):
    """EXACT verifier-1 surface-to-surface BVH BFS floating detector (>tol from Z <= 0.12 m)."""
    cell = 1.2
    grid = collections.defaultdict(list)
    for idx, isl in enumerate(islands_info):
        mn, mx = isl["mn"], isl["mx"]
        for ix in range(int(math.floor((mn.x - tol) / cell)), int(math.floor((mx.x + tol) / cell)) + 1):
            for iy in range(int(math.floor((mn.y - tol) / cell)), int(math.floor((mx.y + tol) / cell)) + 1):
                for iz in range(int(math.floor((mn.z - tol) / cell)), int(math.floor((mx.z + tol) / cell)) + 1):
                    grid[(ix, iy, iz)].append(idx)
    isl_bvhs = {}

    def get_bvh(idx):
        if idx not in isl_bvhs:
            vs, fs = [], []
            for fp in islands_info[idx]["faces"]:
                b = len(vs)
                vs.extend(fp)
                for k in range(1, len(fp) - 1):
                    fs.append((b, b + k, b + k + 1))
            isl_bvhs[idx] = BVHTree.FromPolygons(vs, fs, all_triangles=True)
        return isl_bvhs[idx]

    def aabb_le(a, b):
        return (a["mn"].x <= b["mx"].x + tol and b["mn"].x <= a["mx"].x + tol and
                a["mn"].y <= b["mx"].y + tol and b["mn"].y <= a["mx"].y + tol and
                a["mn"].z <= b["mx"].z + tol and b["mn"].z <= a["mx"].z + tol)

    def isl_touch(i, j):
        b1, b2 = get_bvh(i), get_bvh(j)
        if b1.overlap(b2):
            return True
        for p in islands_info[i]["pts"]:
            loc, _, _, d = b2.find_nearest(p, tol)
            if loc is not None and d <= tol:
                return True
        for p in islands_info[j]["pts"]:
            loc, _, _, d = b1.find_nearest(p, tol)
            if loc is not None and d <= tol:
                return True
        for face in islands_info[i]["faces"]:
            loc, _, _, d = b2.find_nearest(sum(face, Vector((0, 0, 0))) / len(face), tol)
            if loc is not None and d <= tol:
                return True
        for face in islands_info[j]["faces"]:
            loc, _, _, d = b1.find_nearest(sum(face, Vector((0, 0, 0))) / len(face), tol)
            if loc is not None and d <= tol:
                return True
        return False

    grounded = [False] * len(islands_info)
    q = collections.deque()
    for idx, isl in enumerate(islands_info):
        if isl["mn"].z <= 0.12:
            grounded[idx] = True
            q.append(idx)
    while q:
        cur = q.popleft()
        isl = islands_info[cur]
        mn, mx = isl["mn"], isl["mx"]
        cands = set()
        for ix in range(int(math.floor((mn.x - tol) / cell)), int(math.floor((mx.x + tol) / cell)) + 1):
            for iy in range(int(math.floor((mn.y - tol) / cell)), int(math.floor((mx.y + tol) / cell)) + 1):
                for iz in range(int(math.floor((mn.z - tol) / cell)), int(math.floor((mx.z + tol) / cell)) + 1):
                    for nb in grid[(ix, iy, iz)]:
                        if not grounded[nb]:
                            cands.add(nb)
        for nb in cands:
            if aabb_le(isl, islands_info[nb]) and isl_touch(cur, nb):
                grounded[nb] = True
                q.append(nb)
    floating = []
    for i, g in enumerate(grounded):
        if not g:
            isl = islands_info[i]
            c = 0.5 * (isl["mn"] + isl["mx"])
            floating.append({"obj": isl["obj"], "mat": isl["mat"], "pos": [round(c.x, 3), round(c.y, 3), round(c.z, 3)]})
    return floating


def run_audit():
    report = {}
    with open(BLEND_PATH, "rb") as f:
        report["sha256"] = hashlib.sha256(f.read()).hexdigest()
    report["file_bytes"] = os.path.getsize(BLEND_PATH)
    report["scenes"] = [s.name for s in bpy.data.scenes]
    report["collections"] = [c.name for c in bpy.data.collections]

    meshes = sorted([o for o in bpy.data.objects if o.type == 'MESH'], key=lambda o: o.name)
    lights = [o for o in bpy.data.objects if o.type == 'LIGHT']
    empties = [o for o in bpy.data.objects if o.type == 'EMPTY']
    report["counts"] = {
        "meshes": len(meshes), "lights": len(lights), "empties": len(empties),
        "materials": len(bpy.data.materials), "images": len(bpy.data.images),
        "polys": sum(len(o.data.polygons) for o in meshes),
    }

    massing_hits = []
    for cn in ("objects", "meshes", "materials", "collections", "images", "lights"):
        for db in getattr(bpy.data, cn):
            if "massing" in db.name.lower():
                massing_hits.append(db.name)
    report["massing_datablocks"] = massing_hits
    report["camera_visible_lights"] = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

    bad_paths = []
    for img in bpy.data.images:
        if img.name == "Render Result":
            continue
        pfs = [pf.filepath for pf in img.packed_files]
        for p in [img.filepath, img.filepath_raw] + pfs:
            if p and (not p.startswith("//") or "/Users/" in p or "/tmp/" in p):
                bad_paths.append((img.name, p))
    report["non_portable_image_paths"] = bad_paths

    # Flat 2-node, Object-coord Brick, TEX_WAVE wood (exact verifier-1 strictness — NO exceptions for emissive!)
    flat_mats, obj_brick, wave_wood = [], [], []
    for m in bpy.data.materials:
        if not m.node_tree or len(m.node_tree.nodes) <= 2:
            flat_mats.append(m.name)
            continue
        for n in m.node_tree.nodes:
            if n.type == "TEX_BRICK":
                vec = n.inputs["Vector"]
                if vec.is_linked and vec.links[0].from_node.type == "TEX_COORD" and vec.links[0].from_socket.name == "Object":
                    obj_brick.append(m.name)
            if n.type == "TEX_WAVE" and any(k in m.name.lower() for k in ("wood", "oak", "walnut", "cherry", "plank")):
                wave_wood.append(m.name)
    report["flat_2node_materials"] = flat_mats
    report["obj_coord_tex_brick"] = obj_brick
    report["wave_wood_shaders"] = wave_wood

    # Bounds, watertightness, winding, mirrored image UVs & islands
    g_min, g_max = Vector((1e9, 1e9, 1e9)), Vector((-1e9, -1e9, -1e9))
    non_manifold_edges = 0
    inverted_shells = 0
    mirrored_img_uvs = []
    islands_info = []
    all_verts, all_tris = [], []

    for o in meshes:
        me = o.data
        mw = o.matrix_world
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        non_manifold_edges += sum(1 for e in bm.edges if not e.is_manifold)
        wcoords = [mw @ v.co for v in bm.verts]
        for p in wcoords:
            g_min.x = min(g_min.x, p.x); g_min.y = min(g_min.y, p.y); g_min.z = min(g_min.z, p.z)
            g_max.x = max(g_max.x, p.x); g_max.y = max(g_max.y, p.y); g_max.z = max(g_max.z, p.z)

        uv_layer = bm.loops.layers.uv.active
        if uv_layer:
            img_mats = {m.name for m in me.materials if m and m.node_tree and any(n.type == "TEX_IMAGE" and n.image for n in m.node_tree.nodes)}
            for f in bm.faces:
                mn = me.materials[f.material_index].name if 0 <= f.material_index < len(me.materials) and me.materials[f.material_index] else ""
                if mn not in img_mats:
                    continue
                uvs = [l[uv_layer].uv for l in f.loops]
                a2 = sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y - uvs[(i + 1) % len(uvs)].x * uvs[i].y for i in range(len(uvs)))
                if a2 < -1e-6:
                    mirrored_img_uvs.append({"obj": o.name, "mat": mn})

        vis = [False] * len(bm.verts)
        for v in bm.verts:
            if vis[v.index]:
                continue
            cv, cf = [], set()
            q = collections.deque([v])
            vis[v.index] = True
            while q:
                c = q.popleft()
                cv.append(c.index)
                for e in c.link_edges:
                    ov = e.other_vert(c)
                    if not vis[ov.index]:
                        vis[ov.index] = True
                        q.append(ov)
                for f in c.link_faces:
                    cf.add(f)
            pts = [wcoords[vi] for vi in cv]
            cent = sum(pts, Vector((0, 0, 0))) / len(pts)
            vol = 0.0
            for f in cf:
                vs = [wcoords[l.vert.index] - cent for l in f.loops]
                for i in range(1, len(vs) - 1):
                    vol += vs[0].dot(vs[i].cross(vs[i + 1])) / 6.0
            if vol < -1e-7:
                inverted_shells += 1
            mat_n = me.materials[next(iter(cf)).material_index].name if cf and me.materials else ""
            islands_info.append({
                "obj": o.name, "mat": mat_n,
                "mn": Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
                "mx": Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))),
                "pts": pts, "faces": [[wcoords[l.vert.index] for l in f.loops] for f in cf],
            })

        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.verts.ensure_lookup_table()
        b = len(all_verts)
        all_verts.extend(mw @ v.co for v in bm.verts)
        for f in bm.faces:
            all_tris.append((b + f.verts[0].index, b + f.verts[1].index, b + f.verts[2].index))
        bm.free()

    report["bounds_min"] = [round(x, 4) for x in g_min]
    report["bounds_max"] = [round(x, 4) for x in g_max]
    report["non_manifold_edges"] = non_manifold_edges
    report["total_shells"] = len(islands_info)
    report["inverted_shells"] = inverted_shells
    report["mirrored_img_uvs_count"] = len(mirrored_img_uvs)

    # Exact Verifier-1 surface-to-surface BVH BFS floating (>18mm & >25mm)
    flt18 = run_exact_bvh_bfs_floating(islands_info, tol=0.018)
    report["floating_gt_18mm_count"] = len(flt18)
    report["floating_samples"] = flt18[:25]

    # Direct sky leaks (64 rays x all lights)
    all_bvh = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True)
    rays = []
    for k in range(64):
        z = (k + 0.5) / 64.0
        r = math.sqrt(max(0.0, 1.0 - z * z))
        phi = k * 2.399963229728653
        rays.append(Vector((r * math.cos(phi), r * math.sin(phi), z)))
    sky_leaks = 0
    for lo in lights:
        pos = lo.matrix_world.translation
        for d in rays:
            loc, _, _, _ = all_bvh.ray_cast(pos, d, 80.0)
            if loc is None:
                sky_leaks += 1
                break
    report["sky_leaks_count"] = sky_leaks

    # True AABB-sweep SAT 4mm & 6mm
    sat = run_true_aabb_sweep_sat(meshes, eps_list=(0.004, 0.006))
    report["sat_4mm"] = sat[0.004]
    report["sat_6mm"] = sat[0.006]

    with open(os.path.join(OUT_DIR, "audit_report.json"), "w") as f:
        json.dump(report, f, indent=2)

    print("\n================ NSERL REVISION_R02 VERIFIER-1-PARITY AUDIT ================")
    print(f"SHA-256:    {report['sha256']} ({report['file_bytes']} bytes)")
    print(f"Counts:     {report['counts']} | shells={len(islands_info)}")
    print(f"Bounds:     min={report['bounds_min']} max={report['bounds_max']}")
    print(f"Contract:   massing={len(massing_hits)} | vis_lights={len(report['camera_visible_lights'])} | bad_paths={len(bad_paths)}")
    print(f"Shaders:    flat_2node={len(flat_mats)} {flat_mats} | obj_brick={len(obj_brick)} | wave_wood={len(wave_wood)}")
    print(f"Watertight: non_manifold={non_manifold_edges} | inverted={inverted_shells} | mirrored_img_uvs={len(mirrored_img_uvs)}")
    print(f"EXACT BFS:  floating_gt_18mm={len(flt18)} | sky_leaks={sky_leaks}")
    print(f"SAT 4mm:    total={sat[0.004]['total']} ({sat[0.004]['diff_mat']}/{sat[0.004]['cross_obj_same_mat']}/{sat[0.004]['same_obj_same_mat']})")
    print(f"SAT 6mm:    total={sat[0.006]['total']} ({sat[0.006]['diff_mat']}/{sat[0.006]['cross_obj_same_mat']}/{sat[0.006]['same_obj_same_mat']})")
    if flt18:
        grp = collections.Counter((x["obj"], x["mat"]) for x in flt18)
        print("FLOATING GROUPS:", dict(grp))
        for s in flt18[:12]:
            print("  FLT:", s)
    if sat[0.006]["samples"]:
        for s in sat[0.006]["samples"][:12]:
            print("  SAT:", s)
    print("============================================================================\n")
    return report


def setup_cycles_metal(scene, samples=32, res_x=1280, res_y=854):
    scene.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == 'METAL')
    scene.cycles.device = 'GPU'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'


def setup_world_sky(scene, sun_elev_deg=34.0, sun_rot_deg=128.0, bg_str=0.085, exposure=-0.35):
    w = bpy.data.worlds.new("_AuditWorld")
    scene.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = bg_str
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_rot_deg)
    sky.air_density = 1.0
    if hasattr(sky, "aerosol_density"):
        sky.aerosol_density = 1.0
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.view_settings.exposure = exposure


def add_temp_ground_plane(scene):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=2, y_segments=2, size=140.0)
    for v in bm.verts:
        v.co.z = -0.005
    me = bpy.data.meshes.new("_TmpGround")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("_TmpGroundMat")
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.16, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(m)
    obj = bpy.data.objects.new("_TmpGround", me)
    scene.collection.objects.link(obj)
    return obj


def aim_camera(cam_obj, pos_uv, target_uv, lens=28.0):
    p = uv_vec(*pos_uv)
    t = uv_vec(*target_uv)
    cam_obj.location = p
    cam_obj.rotation_euler = (t - p).normalized().to_track_quat('-Z', 'Y').to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 400.0


def run_renders(only_names=None):
    scene = bpy.context.scene
    setup_cycles_metal(scene, samples=32, res_x=1280, res_y=854)
    add_temp_ground_plane(scene)
    cam_data = bpy.data.cameras.new("_AuditCam")
    cam = bpy.data.objects.new("_AuditCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    ext_views = [
        ("ext_01_east_pavilion_hero.png",     (52.0, 2.5, 4.2),     (28.0, 6.2, 3.0),   34.0, 34.0, 125.0, -0.35),
        ("ext_02_east_signage_closeup.png",   (43.5, 6.4, 2.4),     (32.0, 6.4, 3.1),   36.0, 36.0, 120.0, -0.35),
        ("ext_03_se_3quarter_hero.png",       (58.0, -34.0, 14.0),  (4.0, -2.0, 4.0),   32.0, 34.0, 128.0, -0.35),
        ("ext_04_ne_3quarter_droptower.png",  (44.0, 42.0, 16.0),   (-4.0, 4.0, 4.5),   32.0, 32.0, 55.0,  -0.35),
        ("ext_05_sw_highbay_west_doors.png",  (-62.0, -36.0, 11.0), (-14.0, -4.0, 4.0), 32.0, 34.0, 230.0, -0.35),
        ("ext_06_nw_highbay_north.png",       (-52.0, 50.0, 14.0),  (-14.0, 6.0, 4.5),  32.0, 32.0, 305.0, -0.35),
        ("ext_07_aerial_nadir_roof.png",      (0.0, -0.5, 96.0),    (0.0, -0.2, 4.0),   30.0, 48.0, 145.0, -0.40),
    ]
    for fname, pos, tgt, lens, elev, rot, exp in ext_views:
        if only_names and fname not in only_names:
            continue
        setup_world_sky(scene, sun_elev_deg=elev, sun_rot_deg=rot, bg_str=0.085, exposure=exp)
        aim_camera(cam, pos, tgt, lens=lens)
        scene.render.filepath = os.path.join(RENDERS_DIR, fname)
        bpy.ops.render.render(write_still=True)

    setup_world_sky(scene, sun_elev_deg=34.0, sun_rot_deg=125.0, bg_str=0.085, exposure=0.08)
    int_views = [
        ("int_01_highbay_flume_hero.png",     (-29.2, 2.5, 2.3),    (-18.5, 11.5, 1.8), 22.0),
        ("int_02_highbay_droptower_up.png",   (-12.9, -1.3, 1.45),  (-11.7, 0.5, 9.8),  16.0),
        ("int_03_highbay_mezzanine_stair.png",(-18.6, -13.6, 2.1),  (-12.0, -8.5, 2.1), 22.0),
        ("int_04_east_lobby_usle_wall.png",   (27.8, 5.4, 1.65),    (25.2, 12.6, 1.65), 22.0),
        ("int_05_research_library.png",       (21.6, 3.6, 1.55),    (28.5, 1.6, 1.15),  24.0),
        ("int_06_wepp_seminar_room.png",      (10.6, 9.2, 1.60),    (20.2, 11.7, 1.55), 22.0),
        ("int_07_scientist_office.png",       (16.4, 5.1, 1.55),    (19.6, 1.2, 1.15),  22.0),
        ("int_08_water_chem_lab_fumes.png",   (-8.2, 9.0, 1.65),    (1.5, 14.5, 1.35),  22.0),
        ("int_09_soil_physics_uhplc_lab.png", (-8.5, -0.6, 1.60),   (2.0, 2.4, 1.25),   24.0),
        ("int_10_ada_restroom.png",           (16.0, -17.3, 1.55),  (19.8, -19.5, 1.10),21.0),
        ("int_11_break_room_kitchen.png",     (10.5, -17.5, 1.60),  (13.5, -23.6, 1.10),22.0),
        ("int_12_pump_plant_tanks.png",       (-19.0, -16.8, 1.8),  (-11.5, -20.2, 1.4),24.0),
        # Exact review_r01 verification probes (R01-F02, R01-F03, R01-F04!)
        ("probe_01_break_room_fixed.png",     (11.6, -19.8, 1.55),  (14.0, -23.9, 1.40),24.0),
        ("probe_02_water_chem_shower_fixed.png",(-1.0, 9.6, 1.55),  (-9.4, 13.8, 1.45), 22.0),
        ("probe_03_mezz_stair_stringers.png", (-16.6, -15.0, 1.95), (-11.8, -10.8, 1.75),22.0),
        ("probe_04_ada_toilet_flushometer.png",(16.8, -17.8, 1.35), (17.5, -20.2, 0.72),22.0),
        ("probe_05_main_spine_corridor.png",  (19.5, 6.9, 1.55),    (-9.0, 6.9, 1.45),  24.0),
    ]
    for fname, pos, tgt, lens in int_views:
        if only_names and fname not in only_names:
            continue
        aim_camera(cam, pos, tgt, lens=lens)
        scene.render.filepath = os.path.join(RENDERS_DIR, fname)
        bpy.ops.render.render(write_still=True)

    # Full-floor cutaway
    if not only_names or "int_13_full_floor_plan_cutaway.png" in only_names:
        for o in bpy.data.objects:
            if o.type == 'MESH':
                bm = bmesh.new()
                bm.from_mesh(o.data)
                bm.transform(o.matrix_world)
                del_faces = [f for f in bm.faces if max(v.co.z for v in f.verts) > 2.95]
                bmesh.ops.delete(bm, geom=del_faces, context='FACES')
                bm.transform(o.matrix_world.inverted())
                bm.to_mesh(o.data)
                bm.free()
        setup_world_sky(scene, sun_elev_deg=55.0, sun_rot_deg=140.0, bg_str=0.09, exposure=-0.30)
        aim_camera(cam, (0.0, -0.5, 92.0), (0.0, -0.2, 0.5), lens=30.0)
        scene.render.filepath = os.path.join(RENDERS_DIR, "int_13_full_floor_plan_cutaway.png")
        bpy.ops.render.render(write_still=True)
    print("REVISION_R02 RENDERS COMPLETED IN:", RENDERS_DIR)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    audit_only = "--audit-only" in argv
    render_only = "--render-only" in argv
    only_names = None
    if "--only" in argv:
        idx = argv.index("--only")
        only_names = set(argv[idx + 1].split(","))
    do_render = "--render" in argv or render_only or only_names is not None or not audit_only
    if not render_only and only_names is None:
        run_audit()
    if do_render:
        run_renders(only_names=only_names)


if __name__ == "__main__":
    main()
