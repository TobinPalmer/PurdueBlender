#!/usr/bin/env python3
"""
Verifier-parity fresh-open forensic audit + Cycles Metal GPU renders for:
R218 Phi Kappa Psi / Indiana Delta (phi_kappa_psi_fid856) revision_r01
"""
import os
import sys
import math
import json
import time
import hashlib
import collections
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = "/Users/tobin/Documents/Code/Blender/PurdueMap"
BLEND_PATH = os.path.join(ROOT, "modular", "buildings", "phi_kappa_psi_fid856.blend")
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDERS_DIR, exist_ok=True)

UX, UY = 0.8406055332355168, 0.5416477983836291
VX, VY = -0.5416477983836291, 0.8406055332355168


def uv_vec(u, v, z):
    return Vector((u * UX + v * VX, u * UY + v * VY, z))


# =============================================================================
# EXACT 2D-CLIPPED AABB-SWEEP SAT (4mm & 6mm, dot>=0.994, area>=0.1cm2)
# =============================================================================
def _clip_poly_2d(poly, a, b):
    out = []
    n = len(poly)
    if n == 0:
        return out
    dx, dy = b[0] - a[0], b[1] - a[1]
    def inside(p):
        return dx * (p[1] - a[1]) - dy * (p[0] - a[0]) >= -1e-9
    for i in range(n):
        p1 = poly[i]
        p2 = poly[(i + 1) % n]
        i1, i2 = inside(p1), inside(p2)
        if i1 and i2:
            out.append(p2)
        elif i1 and not i2:
            d1 = dx * (p1[1] - a[1]) - dy * (p1[0] - a[0])
            d2 = dx * (p2[1] - a[1]) - dy * (p2[0] - a[0])
            t = d1 / (d1 - d2 + 1e-18)
            out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
        elif not i1 and i2:
            d1 = dx * (p1[1] - a[1]) - dy * (p1[0] - a[0])
            d2 = dx * (p2[1] - a[1]) - dy * (p2[0] - a[0])
            t = d1 / (d1 - d2 + 1e-18)
            out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
            out.append(p2)
    return out


def _tri_overlap_area_2d(t1, t2):
    a1 = (t1[1][0] - t1[0][0]) * (t1[2][1] - t1[0][1]) - (t1[2][0] - t1[0][0]) * (t1[1][1] - t1[0][1])
    if a1 < 0:
        t1 = (t1[0], t1[2], t1[1])
    a2 = (t2[1][0] - t2[0][0]) * (t2[2][1] - t2[0][1]) - (t2[2][0] - t2[0][0]) * (t2[1][1] - t2[0][1])
    if a2 < 0:
        t2 = (t2[0], t2[2], t2[1])
    poly = list(t1)
    for k in range(3):
        poly = _clip_poly_2d(poly, t2[k], t2[(k + 1) % 3])
        if len(poly) < 3:
            return 0.0
    area = 0.0
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        area += poly[i][0] * poly[j][1] - poly[j][0] * poly[i][1]
    return abs(area) * 0.5


def run_true_aabb_sweep_sat(meshes, eps_list=(0.004, 0.006), min_area=1e-5, min_dot=0.994):
    """Exact same-direction AABB-sweep 2D-clipped SAT across ALL mesh triangles (verifier-1 parity)."""
    t0 = time.time()
    tris = []
    for oi, obj in enumerate(meshes):
        me = obj.data
        mw = obj.matrix_world
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.transform(mw)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        # Component IDs so triangles in the same shell are never tested against themselves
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
            n = (p1 - p0).cross(p2 - p0)
            ln = n.length
            if ln < 1e-8:
                continue
            n /= ln
            d = n.dot(p0)
            mn = (min(p0.x, p1.x, p2.x), min(p0.y, p1.y, p2.y), min(p0.z, p1.z, p2.z))
            mx = (max(p0.x, p1.x, p2.x), max(p0.y, p1.y, p2.y), max(p0.z, p1.z, p2.z))
            mat_n = me.materials[f.material_index].name if 0 <= f.material_index < len(me.materials) and me.materials[f.material_index] else ""
            tris.append((p0, p1, p2, n, d, mn, mx, obj.name, mat_n, (oi, vc[f.verts[0].index])))
        bm.free()

    max_eps = max(eps_list)
    res = {e: {"diff_mat": 0, "cross_obj_same_mat": 0, "same_obj_same_mat": 0, "total": 0, "samples": []} for e in eps_list}
    # Bucket strictly by SAME-DIRECTION normal (+n)
    nbuckets = collections.defaultdict(list)
    for idx, t in enumerate(tris):
        n = t[3]
        key = (round(n.x * 40), round(n.y * 40), round(n.z * 40))
        nbuckets[key].append(idx)

    sat_groups = collections.Counter()
    for idxs in nbuckets.values():
        if len(idxs) < 2:
            continue
        idxs.sort(key=lambda i: tris[i][4])
        n_b = len(idxs)
        for a_i in range(n_b):
            ia = idxs[a_i]
            ta = tris[ia]
            da = ta[4]
            mna, mxa = ta[5], ta[6]
            for b_i in range(a_i + 1, n_b):
                ib = idxs[b_i]
                tb = tris[ib]
                dist = abs(tb[4] - da)
                if dist > max_eps:
                    break
                if ta[9] == tb[9]:
                    continue
                mnb, mxb = tb[5], tb[6]
                if mxa[0] < mnb[0] - max_eps or mxb[0] < mna[0] - max_eps:
                    continue
                if mxa[1] < mnb[1] - max_eps or mxb[1] < mna[1] - max_eps:
                    continue
                if mxa[2] < mnb[2] - max_eps or mxb[2] < mna[2] - max_eps:
                    continue
                if ta[3].dot(tb[3]) < min_dot:
                    continue
                n = ta[3]
                up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
                u_ax = n.cross(up).normalized()
                v_ax = n.cross(u_ax).normalized()
                t1 = tuple((p.dot(u_ax), p.dot(v_ax)) for p in (ta[0], ta[1], ta[2]))
                t2 = tuple((p.dot(u_ax), p.dot(v_ax)) for p in (tb[0], tb[1], tb[2]))
                area = _tri_overlap_area_2d(t1, t2)
                if area < min_area:
                    continue
                cj = (tb[0] + tb[1] + tb[2]) * (1.0 / 3.0)
                d_plane = abs(ta[3].dot(cj) - da)
                if d_plane > max_eps:
                    continue
                sat_groups[(ta[7], ta[8], tb[7], tb[8])] += 1
                for eps in eps_list:
                    if d_plane <= eps and dist <= eps:
                        r = res[eps]
                        r["total"] += 1
                        if ta[8] != tb[8]:
                            r["diff_mat"] += 1
                        elif ta[7] != tb[7]:
                            r["cross_obj_same_mat"] += 1
                        else:
                            r["same_obj_same_mat"] += 1
                        if len(r["samples"]) < 25:
                            c = (ta[0] + ta[1] + ta[2]) / 3.0
                            r["samples"].append({
                                "obj_a": ta[7], "mat_a": ta[8], "obj_b": tb[7], "mat_b": tb[8],
                                "dist_mm": round(dist * 1000, 2), "area_cm2": round(area * 1e4, 2),
                                "pos": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                            })
    if sat_groups:
        print("TOP SAT 6mm GROUPS:")
        for k, cnt in sat_groups.most_common(20):
            print(f"  {cnt:5d}x {k}")
    print(f"AABB-sweep SAT checked {len(tris)} tris in {time.time() - t0:.2f}s")
    return res, len(tris)


# =============================================================================
# EXACT SURFACE-TO-SURFACE BVH BFS FLOATING (>18mm & >25mm from Z <= 0.12m)
# =============================================================================
def run_exact_bvh_bfs_floating(islands, tol=0.018):
    n = len(islands)
    bvhs = []
    for isl in islands:
        verts = []
        tris = []
        for fpts in isl["faces"]:
            b = len(verts)
            verts.extend(fpts)
            for k in range(1, len(fpts) - 1):
                tris.append((b, b + k, b + k + 1))
        bvhs.append(BVHTree.FromPolygons(verts, tris, all_triangles=True) if tris else None)

    # Spatial grid for fast neighbor AABB candidate lookup
    cell = 1.25
    grid = collections.defaultdict(list)
    for i, isl in enumerate(islands):
        mn, mx = isl["mn"], isl["mx"]
        for ix in range(int(math.floor((mn.x - tol) / cell)), int(math.floor((mx.x + tol) / cell)) + 1):
            for iy in range(int(math.floor((mn.y - tol) / cell)), int(math.floor((mx.y + tol) / cell)) + 1):
                for iz in range(int(math.floor((mn.z - tol) / cell)), int(math.floor((mx.z + tol) / cell)) + 1):
                    grid[(ix, iy, iz)].append(i)

    def isl_touch(i, j):
        a, b = islands[i], islands[j]
        if a["mx"].x + tol < b["mn"].x or b["mx"].x + tol < a["mn"].x:
            return False
        if a["mx"].y + tol < b["mn"].y or b["mx"].y + tol < a["mn"].y:
            return False
        if a["mx"].z + tol < b["mn"].z or b["mx"].z + tol < a["mn"].z:
            return False
        ba, bb = bvhs[i], bvhs[j]
        if ba is None or bb is None:
            return False
        if ba.overlap(bb):
            return True
        # Sample vertices & face centroids against opposite BVH
        for p in a["pts"]:
            loc, _, _, d = bb.find_nearest(p, tol)
            if loc is not None and d <= tol:
                return True
        for p in b["pts"]:
            loc, _, _, d = ba.find_nearest(p, tol)
            if loc is not None and d <= tol:
                return True
        for fpts in a["faces"]:
            fc = sum(fpts, Vector((0, 0, 0))) / len(fpts)
            loc, _, _, d = bb.find_nearest(fc, tol)
            if loc is not None and d <= tol:
                return True
        for fpts in b["faces"]:
            fc = sum(fpts, Vector((0, 0, 0))) / len(fpts)
            loc, _, _, d = ba.find_nearest(fc, tol)
            if loc is not None and d <= tol:
                return True
        return False

    grounded = [isl["mn"].z <= 0.12 for isl in islands]
    q = collections.deque(i for i, g in enumerate(grounded) if g)
    while q:
        cur = q.popleft()
        mn, mx = islands[cur]["mn"], islands[cur]["mx"]
        cands = set()
        for ix in range(int(math.floor((mn.x - tol) / cell)), int(math.floor((mx.x + tol) / cell)) + 1):
            for iy in range(int(math.floor((mn.y - tol) / cell)), int(math.floor((mx.y + tol) / cell)) + 1):
                for iz in range(int(math.floor((mn.z - tol) / cell)), int(math.floor((mx.z + tol) / cell)) + 1):
                    for j in grid.get((ix, iy, iz), ()):
                        if not grounded[j]:
                            cands.add(j)
        for j in cands:
            if isl_touch(cur, j):
                grounded[j] = True
                q.append(j)

    flt = []
    for i, g in enumerate(grounded):
        if not g:
            isl = islands[i]
            flt.append({
                "obj": isl["obj"], "mat": isl["mat"],
                "mn": [round(x, 3) for x in isl["mn"]],
                "mx": [round(x, 3) for x in isl["mx"]],
            })
    return flt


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
    strays = [o.name for o in bpy.data.objects if o.type not in ('MESH', 'LIGHT', 'EMPTY')]
    report["counts"] = {
        "meshes": len(meshes), "lights": len(lights), "empties": len(empties),
        "materials": len(bpy.data.materials), "images": len(bpy.data.images),
        "polys": sum(len(o.data.polygons) for o in meshes),
    }
    report["stray_objects"] = strays
    report["font_datablocks"] = len(bpy.data.fonts)
    report["curve_datablocks"] = len(bpy.data.curves)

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
            if n.type == "TEX_WAVE" and any(k in m.name.lower() for k in ("wood", "oak", "walnut", "bark", "plank")):
                wave_wood.append(m.name)
    report["flat_2node_materials"] = flat_mats
    report["obj_coord_tex_brick"] = obj_brick
    report["wave_wood_shaders"] = wave_wood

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

    flt18 = run_exact_bvh_bfs_floating(islands_info, tol=0.018)
    report["floating_gt_18mm_count"] = len(flt18)
    report["floating_samples"] = flt18[:25]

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

    sat, total_tris = run_true_aabb_sweep_sat(meshes, eps_list=(0.004, 0.006))
    report["counts"]["tris"] = total_tris
    report["sat_4mm"] = sat[0.004]
    report["sat_6mm"] = sat[0.006]

    with open(os.path.join(OUT_DIR, "audit_report.json"), "w") as f:
        json.dump(report, f, indent=2)

    print("\n================ PHI KAPPA PSI REVISION_R01 VERIFIER-PARITY AUDIT ================")
    print(f"SHA-256:    {report['sha256']} ({report['file_bytes']} bytes)")
    print(f"Counts:     {report['counts']} | shells={len(islands_info)}")
    print(f"Bounds:     min={report['bounds_min']} max={report['bounds_max']}")
    print(f"Contract:   massing={len(massing_hits)} | vis_lights={len(report['camera_visible_lights'])} | bad_paths={len(bad_paths)} | strays={len(strays)} | fonts={len(bpy.data.fonts)}")
    print(f"Shaders:    flat_2node={len(flat_mats)} {flat_mats} | obj_brick={len(obj_brick)} | wave_wood={len(wave_wood)}")
    print(f"Watertight: non_manifold={non_manifold_edges} | inverted={inverted_shells} | mirrored_img_uvs={len(mirrored_img_uvs)}")
    print(f"EXACT BFS:  floating_gt_18mm={len(flt18)} | sky_leaks={sky_leaks}")
    print(f"SAT 4mm:    total={sat[0.004]['total']} ({sat[0.004]['diff_mat']}/{sat[0.004]['cross_obj_same_mat']}/{sat[0.004]['same_obj_same_mat']})")
    print(f"SAT 6mm:    total={sat[0.006]['total']} ({sat[0.006]['diff_mat']}/{sat[0.006]['cross_obj_same_mat']}/{sat[0.006]['same_obj_same_mat']})")
    if flt18:
        grp = collections.Counter((x["obj"], x["mat"]) for x in flt18)
        print("FLOATING GROUPS:", dict(grp))
        for s in flt18[:15]:
            print("  FLT:", s)
    if sat[0.006]["samples"]:
        for s in sat[0.006]["samples"][:15]:
            print("  SAT:", s)
    print("==================================================================================\n")
    return report


def setup_cycles_metal(scene, samples=32, res_x=1152, res_y=768):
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
    bsdf.inputs["Base Color"].default_value = (0.14, 0.17, 0.11, 1.0)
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
    setup_cycles_metal(scene, samples=32, res_x=1152, res_y=768)
    add_temp_ground_plane(scene)
    cam_data = bpy.data.cameras.new("_AuditCam")
    cam = bpy.data.objects.new("_AuditCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    ext_views = [
        # Photo-matched exterior elevations (photo_1, photo_3, photo_4, photo_8, aerial!)
        ("ext_01_nw_front_hero_p1.png",        (-14.5, 34.0, 5.2),   (0.0, 6.0, 7.6),    32.0, 34.0, 295.0, -0.35),
        ("ext_02_nw_portico_closeup.png",      (4.5, 22.0, 4.2),     (0.0, 7.2, 8.2),    32.0, 34.0, 310.0, -0.35),
        ("ext_03_nw_side_portico_p8.png",      (-16.5, 16.5, 2.2),   (-2.0, 8.5, 5.2),   32.0, 34.0, 285.0, -0.35),
        ("ext_04_se_rear_cantilever_p3.png",   (-10.0, -34.0, 5.8),  (0.0, -6.5, 7.8),   32.0, 34.0, 125.0, -0.35),
        ("ext_05_se_rear_oblique_p4.png",      (-22.0, -28.0, 6.2),  (-2.5, -6.5, 7.6),  32.0, 34.0, 135.0, -0.35),
        ("ext_06_ne_3quarter.png",             (36.0, 26.0, 11.5),   (0.0, 0.0, 7.2),    32.0, 34.0, 30.0,  -0.35),
        ("ext_07_sw_3quarter.png",             (-36.0, -24.0, 11.5), (0.0, 0.0, 7.2),    32.0, 34.0, 210.0, -0.35),
        ("ext_08_aerial_nadir.png",            (0.0, 0.0, 64.0),     (0.0, 0.0, 8.0),    30.0, 48.0, 150.0, -0.40),
    ]
    for fname, pos, tgt, lens, elev, rot, exp in ext_views:
        if only_names and fname not in only_names:
            continue
        setup_world_sky(scene, sun_elev_deg=elev, sun_rot_deg=rot, bg_str=0.085, exposure=exp)
        aim_camera(cam, pos, tgt, lens=lens)
        scene.render.filepath = os.path.join(RENDERS_DIR, fname)
        bpy.ops.render.render(write_still=True)

    setup_world_sky(scene, sun_elev_deg=34.0, sun_rot_deg=305.0, bg_str=0.085, exposure=0.10)
    int_views = [
        # Direct photo_5 & photo_6 interior recreations + all 4 levels!
        ("int_01_foyer_crest_stair_p6.png",    (2.9, 3.8, 4.15),     (-2.2, 3.3, 3.65),  21.0),
        ("int_02_formal_lounge_arch_p5.png",   (11.6, -2.6, 4.05),   (5.8, -0.5, 3.75),  21.0),
        ("int_03_formal_lounge_trophies.png",  (6.2, -3.5, 4.10),    (12.2, 0.8, 3.90),  22.0),
        ("int_04_west_study_parlor.png",       (-5.2, 4.4, 4.10),    (-10.5, 0.6, 3.70), 22.0),
        ("int_05_1f_ada_restroom.png",         (-7.6, -5.3, 4.05),   (-5.8, -2.4, 3.45), 20.0),
        ("int_06_ll_dining_hall.png",          (-12.6, 4.5, 1.65),   (-3.0, -1.5, 1.20), 22.0),
        ("int_07_ll_kitchen_rec.png",          (3.2, 4.9, 1.65),     (10.5, 2.2, 1.35),  22.0),
        ("int_08_2f_gallery_oval_window.png",  (3.4, 0.4, 7.35),     (-1.2, 5.2, 7.25),  22.0),
        ("int_09_2f_member_suite.png",         (5.0, 1.8, 7.30),     (8.5, 4.8, 6.80),   22.0),
        ("int_10_2f_communal_bathroom.png",    (-0.2, -5.0, 7.30),   (-2.2, -1.5, 6.90), 22.0),
    ]
    for fname, pos, tgt, lens in int_views:
        if only_names and fname not in only_names:
            continue
        aim_camera(cam, pos, tgt, lens=lens)
        scene.render.filepath = os.path.join(RENDERS_DIR, fname)
        bpy.ops.render.render(write_still=True)

    # 1F Floor-Plan Cutaway (slicing above 1F walls at Z = 5.45 m)
    if not only_names or "int_11_1f_cutaway_plan.png" in only_names:
        for o in bpy.data.objects:
            if o.type == 'MESH':
                bm = bmesh.new()
                bm.from_mesh(o.data)
                bm.transform(o.matrix_world)
                del_faces = [f for f in bm.faces if max(v.co.z for v in f.verts) > 5.45 or max(v.co.z for v in f.verts) < 2.40]
                bmesh.ops.delete(bm, geom=del_faces, context='FACES')
                bm.transform(o.matrix_world.inverted())
                bm.to_mesh(o.data)
                bm.free()
        setup_world_sky(scene, sun_elev_deg=55.0, sun_rot_deg=140.0, bg_str=0.09, exposure=-0.25)
        aim_camera(cam, (0.0, 12.0, 38.0), (0.0, 0.0, 3.0), lens=28.0)
        scene.render.filepath = os.path.join(RENDERS_DIR, "int_11_1f_cutaway_plan.png")
        bpy.ops.render.render(write_still=True)
    print("R218 REVISION_R01 RENDERS COMPLETED IN:", RENDERS_DIR)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    audit_only = "--audit-only" in argv
    only_names = None
    if "--only" in argv:
        idx = argv.index("--only")
        only_names = set(argv[idx + 1].split(","))
    if only_names is None:
        run_audit()
    if not audit_only:
        run_renders(only_names=only_names)


if __name__ == "__main__":
    main()
