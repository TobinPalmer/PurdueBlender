"""
R134 Martin C. Jischke Hall of Biomedical Engineering (MJIS) — Verifier-Parity Audit & Render Suite (revision_r01).
Runs 100% verifier-parity fresh-open technical gates on modular/buildings/massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a.blend:
  - Exact BVH SAT 4mm & 6mm (dot >= 0.994, area >= 1 cm^2, diff_mat / cross_obj / same_obj)
  - Exact component-graph BFS floating islands > 18 mm from Z <= 0.12 m
  - Centroid-referenced outward normals on all closed manifold shells
  - Visible negative/mirrored UVs, blocked exterior glazing, 64-ray sky leaks across all AREA lights
  - Scene/Collection/AssetRoot parenting, packed RGBA images, non-flat materials, invisible lights, 0 stray cameras/fonts/curves/libs
  - Memory-safe Metal GPU Cycles batch rendering (tile_size=512, --filter supported)
"""
import bmesh
import bpy
from collections import defaultdict, deque
import hashlib
import json
import math
import os
from pathlib import Path
import sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
SLUG = "massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a"
BLEND_PATH = ROOT / "modular/buildings" / f"{SLUG}.blend"
OUT_DIR = ROOT / "audit" / SLUG / "second_pass/revision_r01"
EXT_DIR = OUT_DIR / "renders_exterior"
INT_DIR = OUT_DIR / "renders_interior"

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
AUDIT_ONLY = "--audit-only" in ARGV
FILTER_PREFIX = None
if "--filter" in ARGV:
    FILTER_PREFIX = ARGV[ARGV.index("--filter") + 1]

# Research-local origin matching Purdue GIS FID 10 / 407 SW bbox corner
ORIGIN_X = -655.1952
ORIGIN_Y = -607.9069


def to_world(lx, ly, lz):
    return Vector((ORIGIN_X + lx, ORIGIN_Y + ly, lz))


def to_local(p):
    return (p.x - ORIGIN_X, p.y - ORIGIN_Y, p.z)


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
        cur, nxt = poly[i], poly[(i + 1) % n]
        sc, sn = side(cur), side(nxt)
        if sc >= -1e-9:
            out.append(cur)
        if (sc > 1e-9 and sn < -1e-9) or (sc < -1e-9 and sn > 1e-9):
            t = sc / (sc - sn)
            out.append((cur[0] + t * (nxt[0] - cur[0]), cur[1] + t * (nxt[1] - cur[1])))
    return out


def tri_overlap_area_2d(t1, t2):
    def area2(p):
        return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))

    p1 = list(t1) if area2(t1) >= 0 else list(reversed(t1))
    p2 = list(t2) if area2(t2) >= 0 else list(reversed(t2))
    poly = p1
    for i in range(3):
        poly = clip_poly_2d(poly, p2[i], p2[(i + 1) % 3])
        if len(poly) < 3:
            return 0.0
    return abs(area2(poly)) * 0.5


def run_audit():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    root_obj = bpy.data.objects.get("AssetRoot")
    unparented = [o.name for o in bpy.data.objects if o != root_obj and o.parent != root_obj]

    report = {
        "blend_path": str(BLEND_PATH),
        "size_bytes": os.path.getsize(BLEND_PATH),
        "sha256": sha256_file(BLEND_PATH),
        "scene_name": scene.name,
        "all_scenes": [s.name for s in bpy.data.scenes],
        "collections": [c.name for c in bpy.data.collections],
        "root_ok": (root_obj is not None and root_obj.type == "EMPTY" and len(unparented) == 0),
        "unparented_objects": unparented,
        "cameras_count": len(bpy.data.cameras),
        "fonts_count": len(bpy.data.fonts),
        "curves_count": len(bpy.data.curves),
        "libraries_count": len(bpy.data.libraries),
    }

    packed_imgs, unpacked_imgs, broken_imgs = [], [], []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        if img.packed_file is None:
            unpacked_imgs.append(img.name)
        else:
            packed_imgs.append({"name": img.name, "size": list(img.size), "filepath": img.filepath})
            if img.size[0] == 0 or img.size[1] == 0:
                broken_imgs.append(img.name)
    report["packed_images_count"] = len(packed_imgs)
    report["unpacked_images"] = unpacked_imgs
    report["broken_images"] = broken_imgs

    flat_2node = [m.name for m in bpy.data.materials if (not m.use_nodes or m.node_tree is None or len(m.node_tree.nodes) <= 2)]
    report["materials_total"] = len(bpy.data.materials)
    report["flat_2node_materials"] = flat_2node

    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    vis_lights = [l.name for l in lights if (l.visible_camera or l.visible_glossy or l.visible_transmission)]
    report["lights_total"] = len(lights)
    report["visible_lights"] = vis_lights

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    report["mesh_objects_count"] = len(mesh_objs)

    all_verts, all_tris, tri_meta = [], [], []
    min_xyz, max_xyz = [1e9, 1e9, 1e9], [-1e9, -1e9, -1e9]
    total_verts = total_polys = islands_total = closed_islands = 0
    inverted_shells, islands_info, neg_uv_visible = [], [], []
    neg_uv_buried = 0

    for obj in mesh_objs:
        me, mw = obj.data, obj.matrix_world
        total_verts += len(me.vertices)
        total_polys += len(me.polygons)
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        uv_layer = bm.loops.layers.uv.active
        wcoords = [mw @ v.co for v in bm.verts]
        for p in wcoords:
            for k in range(3):
                if p[k] < min_xyz[k]:
                    min_xyz[k] = p[k]
                if p[k] > max_xyz[k]:
                    max_xyz[k] = p[k]

        if uv_layer is not None:
            for f in bm.faces:
                if len(f.loops) < 3:
                    continue
                uvs = [l[uv_layer].uv for l in f.loops]
                a2 = sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y - uvs[(i + 1) % len(uvs)].x * uvs[i].y for i in range(len(uvs)))
                if a2 < -1e-6:
                    n = (mw.to_3x3() @ f.normal).normalized()
                    fc = mw @ f.calc_center_median()
                    if n.z < -0.95 and fc.z <= 0.20:
                        neg_uv_buried += 1
                    else:
                        mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
                        neg_uv_visible.append({"obj": obj.name, "mat": mn, "local": [round(x, 2) for x in to_local(fc)]})

        visited = [False] * len(bm.verts)
        for v in bm.verts:
            if visited[v.index]:
                continue
            comp_verts, comp_faces = [], set()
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
            is_closed = len(comp_faces) >= 4 and all(len(e.link_faces) == 2 for f in comp_faces for e in f.edges)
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
                    inverted_shells.append({"obj": obj.name, "vol": round(vol, 6), "mats": mats, "local": [round(x, 2) for x in to_local(cent)]})
            mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            mats = sorted({me.materials[f.material_index].name for f in comp_faces if 0 <= f.material_index < len(me.materials) and me.materials[f.material_index]})
            islands_info.append({
                "id": islands_total - 1, "obj": obj.name, "mats": mats, "mn": mn, "mx": mx, "pts": pts,
                "faces": [[wcoords[l.vert.index] for l in f.loops] for f in comp_faces],
            })

        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        base_idx = len(all_verts)
        for v in bm.verts:
            all_verts.append(mw @ v.co)
        for f in bm.faces:
            mat_n = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
            idxs = (base_idx + f.verts[0].index, base_idx + f.verts[1].index, base_idx + f.verts[2].index)
            p0, p1, p2 = all_verts[idxs[0]], all_verts[idxs[1]], all_verts[idxs[2]]
            cr = (p1 - p0).cross(p2 - p0)
            area = cr.length * 0.5
            if area < 1e-8:
                continue
            n = cr.normalized()
            all_tris.append(idxs)
            tri_meta.append((obj.name, mat_n, n, n.dot(p0), (p0, p1, p2), area))
        bm.free()

    report["total_verts"] = total_verts
    report["total_polys"] = total_polys
    report["z_min_m"] = round(min_xyz[2], 4)
    report["z_max_m"] = round(max_xyz[2], 4)
    report["bounds_world_xy_m"] = [round(min_xyz[0], 3), round(min_xyz[1], 3), round(max_xyz[0], 3), round(max_xyz[1], 3)]
    report["islands_total"] = islands_total
    report["closed_islands"] = closed_islands
    report["inverted_closed_shells"] = len(inverted_shells)
    report["inverted_shell_samples"] = inverted_shells[:10]
    report["neg_uv_visible_count"] = len(neg_uv_visible)
    report["neg_uv_buried_count"] = neg_uv_buried
    report["neg_uv_visible_samples"] = neg_uv_visible[:10]

    # Exact BVH SAT 4mm & 6mm audit
    bvh_sat = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True, epsilon=0.0065)
    pairs = bvh_sat.overlap(bvh_sat)
    sat4 = {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []}
    sat6 = {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []}
    seen = set()
    for i, j in pairs:
        if i >= j or (i, j) in seen:
            continue
        seen.add((i, j))
        o1, m1, n1, d1, v1, _ = tri_meta[i]
        o2, m2, n2, d2, v2, _ = tri_meta[j]
        if n1.dot(n2) < 0.994:
            continue
        c2 = (v2[0] + v2[1] + v2[2]) / 3.0
        dist = abs(n1.dot(c2) - d1)
        if dist > 0.006:
            continue
        up = Vector((0, 0, 1)) if abs(n1.z) < 0.9 else Vector((1, 0, 0))
        u_ax = n1.cross(up).normalized()
        v_ax = n1.cross(u_ax).normalized()
        ov_area = tri_overlap_area_2d([(p.dot(u_ax), p.dot(v_ax)) for p in v1], [(p.dot(u_ax), p.dot(v_ax)) for p in v2])
        if ov_area < 1e-4:
            continue
        cat = "diff_mat" if m1 != m2 else ("cross_obj_same_mat" if o1 != o2 else "same_obj_same_mat")
        rec = {"o1": o1, "m1": m1, "o2": o2, "m2": m2, "dist_mm": round(dist * 1000, 2), "area_cm2": round(ov_area * 1e4, 2), "local": [round(x, 2) for x in to_local(c2)]}
        sat6[cat].append(rec)
        if dist <= 0.004:
            sat4[cat].append(rec)
    report["sat_4mm"] = {k: len(v) for k, v in sat4.items()}
    report["sat_6mm"] = {k: len(v) for k, v in sat6.items()}
    report["sat_4mm_samples"] = {k: v[:10] for k, v in sat4.items()}
    report["sat_6mm_samples"] = {k: v[:10] for k, v in sat6.items()}

    # Exact Verifier-Parity Component-Graph BFS Floating Check (tol = 18 mm from Z <= 0.12 m)
    TOL = 0.018
    cell = 2.0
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
                base = len(vs)
                vs.extend(fp)
                for k in range(1, len(fp) - 1):
                    fs.append((base, base + k, base + k + 1))
            isl_bvhs[idx] = BVHTree.FromPolygons(vs, fs, all_triangles=True)
        return isl_bvhs[idx]

    def aabb_le(a, b, tol):
        return (a["mn"].x <= b["mx"].x + tol and b["mn"].x <= a["mx"].x + tol and
                a["mn"].y <= b["mx"].y + tol and b["mn"].y <= a["mx"].y + tol and
                a["mn"].z <= b["mx"].z + tol and b["mn"].z <= a["mx"].z + tol)

    def isl_touch(i, j, tol):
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
            c = sum(face, Vector((0, 0, 0))) / len(face)
            loc, _, _, d = b2.find_nearest(c, tol)
            if loc is not None and d <= tol:
                return True
        for face in islands_info[j]["faces"]:
            c = sum(face, Vector((0, 0, 0))) / len(face)
            loc, _, _, d = b1.find_nearest(c, tol)
            if loc is not None and d <= tol:
                return True
        return False

    grounded = [False] * len(islands_info)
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
                        if not grounded[nb]:
                            cands.add(nb)
        for nb in cands:
            if aabb_le(isl, islands_info[nb], TOL) and isl_touch(cur, nb, TOL):
                grounded[nb] = True
                q.append(nb)

    g_verts, g_tris = [], []
    for idx, isl in enumerate(islands_info):
        if not grounded[idx]:
            continue
        for fp in isl["faces"]:
            base = len(g_verts)
            g_verts.extend(fp)
            for k in range(1, len(fp) - 1):
                g_tris.append((base, base + k, base + k + 1))
    g_bvh = BVHTree.FromPolygons(g_verts, g_tris, all_triangles=True) if g_tris else None

    floating = []
    for idx, isl in enumerate(islands_info):
        if grounded[idx]:
            continue
        min_d = 999.0
        if g_bvh is not None:
            for p in isl["pts"]:
                loc, _, _, d = g_bvh.find_nearest(p)
                if loc is not None and d < min_d:
                    min_d = d
        c = (isl["mn"] + isl["mx"]) * 0.5
        floating.append({"obj": isl["obj"], "mats": isl["mats"], "dist_mm": round(min_d * 1000, 1), "local": [round(x, 2) for x in to_local(c)]})
    floating.sort(key=lambda x: -x["dist_mm"])
    report["floating_gt_18mm_count"] = len(floating)
    report["floating_samples"] = floating[:15]

    # Exterior glazing clearance check (MJIS_Vision_Glass panes in MJIS_Exterior_CurtainWalls_Glazing)
    ng_verts, ng_tris, glass_panes = [], [], []
    for obj in mesh_objs:
        me, mw = obj.data, obj.matrix_world
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces:
            mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
            pts = [mw @ l.vert.co for l in f.loops]
            if mn == "MJIS_Vision_Glass" and obj.name == "MJIS_Exterior_CurtainWalls_Glazing":
                if f.calc_area() > 0.15:
                    fc = sum(pts, Vector((0, 0, 0))) / len(pts)
                    n = (mw.to_3x3() @ f.normal).normalized()
                    glass_panes.append((obj.name, mn, fc, n, to_local(fc)))
            elif "Glass" not in mn:
                base = len(ng_verts)
                ng_verts.extend(pts)
                for k in range(1, len(pts) - 1):
                    ng_tris.append((base, base + k, base + k + 1))
        bm.free()

    ng_bvh = BVHTree.FromPolygons(ng_verts, ng_tris, all_triangles=True)
    blocked = []
    for oname, mn, fc, n, lxyz in glass_panes:
        hp, _, _, dp = ng_bvh.ray_cast(fc + n * 0.04, n, 0.30)
        hm, _, _, dm = ng_bvh.ray_cast(fc - n * 0.04, -n, 0.30)
        if hp is not None or hm is not None:
            blocked.append({"local": [round(x, 2) for x in lxyz], "dp": round(dp, 3) if hp else None, "dm": round(dm, 3) if hm else None})
    report["exterior_glass_panes_checked"] = len(glass_panes)
    report["blocked_glazing_count"] = len(blocked)
    report["blocked_glazing_samples"] = blocked[:12]

    # Direct sky leaks (64 golden-spiral upward rays from every light)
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
            hit, _, _, _ = full_bvh.ray_cast(orig, dvec, 60.0)
            if hit is None:
                leaks_here += 1
        if leaks_here > 0:
            sky_leaks.append({"light": l.name, "leaked_rays": leaks_here, "local": [round(x, 2) for x in to_local(orig)]})
    report["sky_leaks_count"] = len(sky_leaks)
    report["sky_leaks"] = sky_leaks

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "audit_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("=== R134 MJIS VERIFIER-PARITY AUDIT REPORT ===")
    print(json.dumps(report, indent=2))
    return report


def setup_render():
    scene = bpy.context.scene
    EXT_DIR.mkdir(parents=True, exist_ok=True)
    INT_DIR.mkdir(parents=True, exist_ok=True)

    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.use_auto_tile = True
    scene.cycles.tile_size = 512
    scene.cycles.samples = 48
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 854
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("AuditSky")
    scene.world = world
    world.use_nodes = True
    wn, wl = world.node_tree.nodes, world.node_tree.links
    wn.clear()
    w_out = wn.new("ShaderNodeOutputWorld")
    w_bg = wn.new("ShaderNodeBackground")
    w_sky = wn.new("ShaderNodeTexSky")
    w_sky.sky_type = "MULTIPLE_SCATTERING"
    w_sky.sun_elevation = math.radians(32.0)
    w_sky.sun_rotation = math.radians(215.0)
    w_bg.inputs["Strength"].default_value = 0.08
    wl.new(w_sky.outputs["Color"], w_bg.inputs["Color"])
    wl.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

    # Temporary campus lawn plane at Z = -0.006 (render-only!)
    bm_g = bmesh.new()
    bmesh.ops.create_grid(bm_g, x_segments=1, y_segments=1, size=240.0)
    me_g = bpy.data.meshes.new("_TempLawn")
    bm_g.to_mesh(me_g)
    bm_g.free()
    ob_g = bpy.data.objects.new("_TempLawn", me_g)
    ob_g.location = to_world(42.0, 28.0, -0.006)
    m_g = bpy.data.materials.new("_TempLawnMat")
    m_g.use_nodes = True
    m_g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.22, 0.09, 1.0)
    m_g.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me_g.materials.append(m_g)
    scene.collection.objects.link(ob_g)

    cam_data = bpy.data.cameras.new("_AuditCam")
    cam_obj = bpy.data.objects.new("_AuditCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj, w_sky


if AUDIT_ONLY:
    run_audit()
    sys.exit(0)

bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
cam_obj, w_sky = setup_render()
scene = bpy.context.scene
cam_data = cam_obj.data


def render_shot(out_path, eye_loc, tgt_loc, lens=28.0, ortho_scale=None, exposure=0.0, samples=48, hide_objs=None, sun_rot=215.0, sun_elev=32.0, clip_start=0.05):
    if FILTER_PREFIX and not any(out_path.name.startswith(p) for p in FILTER_PREFIX.split(",")):
        return
    w_sky.sun_rotation = math.radians(sun_rot)
    w_sky.sun_elevation = math.radians(sun_elev)
    hidden = []
    for hn in (hide_objs or []):
        o = bpy.data.objects.get(hn)
        if o is not None:
            o.hide_render = True
            hidden.append(o)
    cam_obj.location = to_world(*eye_loc)
    tgt_w = to_world(*tgt_loc)
    direction = tgt_w - cam_obj.location
    if ortho_scale is not None and abs(direction.x) < 1e-4 and abs(direction.y) < 1e-4:
        cam_obj.rotation_euler = (0.0, 0.0, 0.0)
    else:
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.type = "PERSP"
        cam_data.lens = lens
    cam_data.clip_start = clip_start
    cam_data.clip_end = 400.0
    scene.view_settings.exposure = exposure
    scene.cycles.samples = samples
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    for o in hidden:
        o.hide_render = False
    print(f"[RENDER] {out_path.name}")


# --- EXTERIOR RENDERS (8 primary viewpoints matching COMMONS-2019-SW, PUR-EVENTS-W, EDUSNAP-05-SE, EDUSNAP-06-NE, COMMONS-2006-NW & ORTHO!) ---
render_shot(EXT_DIR / "ext_01_sw_south_hero.png", (-22.0, -30.0, 3.2), (24.0, 12.0, 8.2), lens=28.0, exposure=-0.25, samples=56, sun_rot=225.0)
render_shot(EXT_DIR / "ext_02_west_concave_oblique.png", (-26.0, 38.0, 2.8), (12.0, 32.0, 8.0), lens=26.0, exposure=-0.25, samples=56, sun_rot=240.0)
render_shot(EXT_DIR / "ext_03_se_innovation_wing.png", (102.0, -24.0, 3.2), (72.0, 12.0, 8.2), lens=30.0, exposure=-0.25, samples=56, sun_rot=140.0)
render_shot(EXT_DIR / "ext_04_ne_courtyard.png", (92.0, 68.0, 3.4), (56.0, 30.0, 8.0), lens=28.0, exposure=-0.25, samples=56, sun_rot=45.0)
render_shot(EXT_DIR / "ext_05_nw_service_court.png", (-20.0, 74.0, 3.2), (16.0, 44.0, 8.0), lens=28.0, exposure=-0.25, samples=48, sun_rot=315.0)
render_shot(EXT_DIR / "ext_06_top_ortho_roof.png", (42.5, 29.0, 95.0), (42.5, 29.0, 0.0), ortho_scale=96.0, exposure=-0.30, samples=48, sun_rot=200.0)
render_shot(EXT_DIR / "ext_07_aerial_se_elevated.png", (108.0, -34.0, 38.0), (42.0, 24.0, 7.0), lens=28.0, exposure=-0.25, samples=48, sun_rot=145.0)
render_shot(EXT_DIR / "ext_08_sw_signage_close.png", (-4.0, -14.0, 2.5), (6.5, 2.8, 5.2), lens=36.0, exposure=-0.25, samples=56, sun_rot=215.0)

# --- INTERIOR HERO RENDERS (12 spaces + 3 uncropped full-floor plan cutaways!) ---
render_shot(INT_DIR / "int_01_f1_se_lobby_vestibule.png", (68.0, 10.6, 1.85), (78.5, 5.4, 1.75), lens=21.0, exposure=0.20, samples=56)
render_shot(INT_DIR / "int_02_f1_active_learning_classroom.png", (78.2, 20.8, 1.90), (57.5, 20.5, 1.80), lens=21.0, exposure=0.20, samples=56)
render_shot(INT_DIR / "int_03_f1_auditorium_mjis1001.png", (11.8, 13.8, 2.30), (6.5, 4.8, 1.70), lens=21.0, exposure=0.25, samples=48)
render_shot(INT_DIR / "int_04_f1_west_atrium_elevators.png", (25.0, 12.2, 1.85), (31.5, 14.8, 1.75), lens=20.0, exposure=0.25, samples=48)
render_shot(INT_DIR / "int_05_f1_teaching_wet_lab.png", (14.2, 27.0, 1.85), (19.5, 43.0, 1.55), lens=21.0, exposure=0.20, samples=48)
render_shot(INT_DIR / "int_06_f2_se_corner_lounge_pendants.png", (75.8, 8.6, 7.15), (79.6, 3.6, 6.85), lens=22.0, exposure=0.15, samples=56)
render_shot(INT_DIR / "int_07_f2_grad_writeup_bullpen.png", (62.5, 4.2, 7.20), (74.5, 8.8, 6.90), lens=21.0, exposure=0.20, samples=56)
render_shot(INT_DIR / "int_08_f2_innov_wet_lab.png", (59.0, 16.5, 7.20), (77.0, 23.0, 6.85), lens=21.0, exposure=0.20, samples=56)
render_shot(INT_DIR / "int_09_f2_sw_stair_gallery.png", (21.5, 11.2, 7.25), (24.5, 3.5, 6.30), lens=21.0, exposure=0.20, samples=48)
render_shot(INT_DIR / "int_10_f2_restroom_stalls.png", (18.2, 47.7, 7.15), (18.8, 52.0, 6.80), lens=16.5, exposure=0.25, samples=48)
render_shot(INT_DIR / "int_11_f3_se_sky_lounge.png", (75.8, 8.6, 12.10), (79.6, 3.6, 11.75), lens=22.0, exposure=0.15, samples=48)
render_shot(INT_DIR / "int_12_f3_mjis3001_boardroom.png", (2.0, 5.2, 12.15), (9.8, 11.8, 11.65), lens=21.0, exposure=0.20, samples=48)

# Uncropped full-floor plan cutaways (3 floors cleanly sliced via ortho clip_start!)
render_shot(
    INT_DIR / "int_cut_01_floor1.png", (42.5, 29.0, 88.0), (42.5, 29.0, 0.5),
    ortho_scale=92.0, exposure=0.35, samples=40, clip_start=84.10,
    hide_objs=["MJIS_Roof_Mechanical_Flues", "MJIS_Interior_F2_Walls_Trim", "MJIS_Interior_F2_Furnishings", "MJIS_Interior_F3_Walls_Trim", "MJIS_Interior_F3_Furnishings"],
)
render_shot(
    INT_DIR / "int_cut_02_floor2.png", (42.5, 29.0, 88.0), (42.5, 29.0, 5.5),
    ortho_scale=92.0, exposure=0.35, samples=40, clip_start=79.60,
    hide_objs=["MJIS_Roof_Mechanical_Flues", "MJIS_Interior_F3_Walls_Trim", "MJIS_Interior_F3_Furnishings"],
)
render_shot(
    INT_DIR / "int_cut_03_floor3.png", (42.5, 29.0, 88.0), (42.5, 29.0, 10.5),
    ortho_scale=92.0, exposure=0.35, samples=40, clip_start=74.30,
    hide_objs=["MJIS_Roof_Mechanical_Flues"],
)
print("[DONE] MJIS revision_r01 renders complete!")
