"""Independent Second-Pass Review (review_r02) Technical Inspection & Cycles METAL GPU Verification Renderer
for Rank 188: First Street Towers, West (FSTW) (massing_first_street_towers_west_fstw_b6c3bbe).
Read-only on the saved .blend asset; writes strictly under review_r02/.
"""

import bpy
import bmesh
import math
import json
import os
import hashlib
import time
from collections import defaultdict, Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_first_street_towers_west_fstw_b6c3bbe.blend"
MANIFEST_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/manifest.json"
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/review_r02"
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")

EXPECTED_SHA = "049654f550b8f64b1c7f6f2e02f10e89dfcae85603e8e2fedbbe0010ce0f3b60"
EXPECTED_SCENE = "Building_massing_first_street_towers_west_fstw_b6c3bbe"
EXPECTED_COLLECTION = "Asset_massing_first_street_towers_west_fstw_b6c3bbe"
EXPECTED_ROOT = "AssetRoot_massing_first_street_towers_west_fstw_b6c3bbe"

# Campus world spine center (+dx = East, +dy = North, +z = Up)
CX = -990.226
CY = -279.525


def dxyz_to_world(dx, dy, z):
    return Vector((CX + dx, CY + dy, z))


def world_to_dxyz(p):
    return (p.x - CX, p.y - CY, p.z)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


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


def clip_poly_2d_by_tri(subject, clip_tri):
    (x0, y0), (x1, y1), (x2, y2) = clip_tri
    area2 = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
    if abs(area2) < 1e-14:
        return []
    if area2 < 0:
        clip_tri = [clip_tri[0], clip_tri[2], clip_tri[1]]

    output = list(subject)
    for i in range(3):
        if not output:
            return []
        ax, ay = clip_tri[i]
        bx, by = clip_tri[(i + 1) % 3]
        ex, ey = bx - ax, by - ay
        inp = output
        output = []
        s = inp[-1]
        s_in = (ex * (s[1] - ay) - ey * (s[0] - ax)) >= -1e-11
        for e in inp:
            e_in = (ex * (e[1] - ay) - ey * (e[0] - ax)) >= -1e-11
            if e_in:
                if not s_in:
                    dx, dy = e[0] - s[0], e[1] - s[1]
                    denom = ex * dy - ey * dx
                    if abs(denom) > 1e-16:
                        t = (ex * (ay - s[1]) - ey * (ax - s[0])) / denom
                        output.append((s[0] + t * dx, s[1] + t * dy))
                output.append(e)
            elif s_in:
                dx, dy = e[0] - s[0], e[1] - s[1]
                denom = ex * dy - ey * dx
                if abs(denom) > 1e-16:
                    t = (ex * (ay - s[1]) - ey * (ax - s[0])) / denom
                    output.append((s[0] + t * dx, s[1] + t * dy))
            s, s_in = e, e_in
    return output


def run_sat_coplanar_audit(mesh_objs, tolerances=(0.004, 0.006), min_area=1e-5, cos_tol=0.9985):
    t0 = time.time()
    all_verts = []
    all_tris_idx = []
    tri_meta = []

    depsgraph = bpy.context.evaluated_depsgraph_get()
    for obj in mesh_objs:
        ev = obj.evaluated_get(depsgraph)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        mw = obj.matrix_world
        mats = [m.name if m else "<NONE>" for m in obj.data.materials]
        base_v = len(all_verts)
        wverts = [mw @ v.co for v in me.vertices]
        all_verts.extend(wverts)

        for lt in me.loop_triangles:
            i0, i1, i2 = lt.vertices
            v0, v1, v2 = wverts[i0], wverts[i1], wverts[i2]
            cr = (v1 - v0).cross(v2 - v0)
            area2 = cr.length
            if area2 < 2e-7:
                continue
            n = cr / area2
            d = n.dot(v0)
            ref = Vector((1.0, 0.0, 0.0)) if abs(n.x) < 0.8 else Vector((0.0, 1.0, 0.0))
            t_u = n.cross(ref).normalized()
            t_v = n.cross(t_u).normalized()
            m_idx = lt.material_index
            mat_name = mats[m_idx] if 0 <= m_idx < len(mats) else "<NONE>"
            all_tris_idx.append((base_v + i0, base_v + i1, base_v + i2))
            tri_meta.append((obj.name, mat_name, lt.polygon_index, v0, v1, v2, n, d, t_u, t_v))

        ev.to_mesh_clear()

    max_tol = max(tolerances)
    bvh = BVHTree.FromPolygons(all_verts, all_tris_idx, all_triangles=True, epsilon=max_tol + 0.001)
    pairs = bvh.overlap(bvh)

    results = {}
    for tol in tolerances:
        key = f"{int(round(tol * 1000))}mm"
        results[key] = {
            "diff_mat": {"same_normal_count": 0, "opp_normal_count": 0, "total_count": 0, "by_pair": defaultdict(int), "same_normal_samples": []},
            "cross_obj_same_mat": {"same_normal_count": 0, "opp_normal_count": 0, "total_count": 0, "by_pair": defaultdict(int), "same_normal_samples": []},
            "same_obj_same_mat": {"same_normal_count": 0, "opp_normal_count": 0, "total_count": 0, "by_pair": defaultdict(int), "same_normal_samples": []},
        }

    for i, j in pairs:
        if i >= j:
            continue
        mi = tri_meta[i]
        mj = tri_meta[j]
        obj_i, mat_i, poly_i, vi0, vi1, vi2, ni, di, tui, tvi = mi
        obj_j, mat_j, poly_j, vj0, vj1, vj2, nj, dj, tuj, tvj = mj

        if obj_i == obj_j and poly_i == poly_j:
            continue

        dot_n = ni.dot(nj)
        if abs(dot_n) < cos_tol:
            continue

        if min(abs(ni.dot(vj0) - di), abs(ni.dot(vj1) - di), abs(ni.dot(vj2) - di)) > max_tol:
            continue

        def proj2(v):
            dv = v - vi0
            return (dv.dot(tui), dv.dot(tvi))

        inter = clip_poly_2d_by_tri([proj2(vj0), proj2(vj1), proj2(vj2)], [(0.0, 0.0), proj2(vi1), proj2(vi2)])
        if len(inter) < 3:
            continue
        area = poly_area_2d(inter)
        if area < min_area:
            continue

        cx = sum(p[0] for p in inter) / len(inter)
        cy = sum(p[1] for p in inter) / len(inter)
        c3d_on_i = vi0 + tui * cx + tvi * cy
        sep_dist = abs(nj.dot(c3d_on_i) - dj)
        if sep_dist > max_tol:
            continue

        if mat_i != mat_j:
            cat = "diff_mat"
        elif obj_i != obj_j:
            cat = "cross_obj_same_mat"
        else:
            cat = "same_obj_same_mat"

        same_normal = dot_n > 0.0
        dxyz = world_to_dxyz(c3d_on_i)
        pair_label = f"{obj_i}:{mat_i} <-> {obj_j}:{mat_j} ({'sameN' if same_normal else 'oppN'})"

        for tol in tolerances:
            if sep_dist <= tol:
                key = f"{int(round(tol * 1000))}mm"
                bucket = results[key][cat]
                bucket["total_count"] += 1
                if same_normal:
                    bucket["same_normal_count"] += 1
                    if len(bucket["same_normal_samples"]) < 15:
                        bucket["same_normal_samples"].append({
                            "obj_a": obj_i, "mat_a": mat_i, "obj_b": obj_j, "mat_b": mat_j,
                            "sep_mm": round(sep_dist * 1000.0, 3), "overlap_cm2": round(area * 10000.0, 2),
                            "dxyz": [round(dxyz[0], 2), round(dxyz[1], 2), round(dxyz[2], 2)],
                        })
                else:
                    bucket["opp_normal_count"] += 1
                bucket["by_pair"][pair_label] += 1

    for tol_key in results:
        for cat in results[tol_key]:
            top_pairs = sorted(results[tol_key][cat]["by_pair"].items(), key=lambda kv: -kv[1])[:25]
            results[tol_key][cat]["by_pair"] = dict(top_pairs)

    return {
        "triangles_tested": len(tri_meta),
        "bvh_candidate_pairs": len(pairs),
        "elapsed_s": round(time.time() - t0, 2),
        "results": results,
    }


def check_normals_centroid(mesh_objs):
    """Centroid-referenced signed volume check for all closed manifold components."""
    report = {}
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for obj in mesh_objs:
        ev = obj.evaluated_get(depsgraph)
        me = ev.to_mesh()
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.transform(obj.matrix_world)
        bm.faces.ensure_lookup_table()
        mats = [m.name if m else "<NONE>" for m in obj.data.materials]
        visited = set()
        pos_c = 0
        neg_c = 0
        open_c = 0
        neg_samples = []
        for f in bm.faces:
            if f.index in visited:
                continue
            comp = []
            stack = [f]
            visited.add(f.index)
            while stack:
                cur = stack.pop()
                comp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            edges = set(e for fc in comp for e in fc.edges)
            if not all(len(e.link_faces) == 2 for e in edges):
                open_c += 1
                continue
            pts = [v.co for fc in comp for v in fc.verts]
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            vol = 0.0
            for fc in comp:
                v0 = fc.verts[0].co - c
                for k in range(1, len(fc.verts) - 1):
                    v1 = fc.verts[k].co - c
                    v2 = fc.verts[k + 1].co - c
                    vol += v0.dot(v1.cross(v2)) / 6.0
            if vol > 1e-8:
                pos_c += 1
            elif vol < -1e-8:
                neg_c += 1
                if len(neg_samples) < 10:
                    dxyz = world_to_dxyz(c)
                    m = mats[comp[0].material_index] if comp[0].material_index < len(mats) else "<NONE>"
                    neg_samples.append({
                        "mat": m,
                        "vol_m3": round(vol, 6),
                        "faces": len(comp),
                        "dxyz": [round(dxyz[0], 2), round(dxyz[1], 2), round(dxyz[2], 2)],
                    })
        bm.free()
        ev.to_mesh_clear()
        report[obj.name] = {
            "closed_outward": pos_c,
            "closed_inverted": neg_c,
            "open_components": open_c,
            "inverted_samples": neg_samples,
        }
    return report


def check_floating_furnishings(mesh_objs):
    """Check furniture/fixture meshes against structural/shell meshes for floating groups (>18 mm)."""
    support_verts, support_polys = [], []
    v_off = 0
    furn_objs = []
    for obj in mesh_objs:
        nl = obj.name.lower()
        if any(k in nl for k in ("furn", "prop", "decor", "fixture", "sign")):
            furn_objs.append(obj)
        else:
            mw = obj.matrix_world
            me = obj.data
            for v in me.vertices:
                support_verts.append(mw @ v.co)
            for p in me.polygons:
                support_polys.append([vi + v_off for vi in p.vertices])
            v_off += len(me.vertices)

    if not support_polys or not furn_objs:
        return {"furn_objects_checked": [o.name for o in furn_objs], "floating_groups_gt_18mm": 0, "samples": []}

    support_bvh = BVHTree.FromPolygons(support_verts, support_polys)
    floating = []

    for obj in furn_objs:
        mw = obj.matrix_world
        me = obj.data
        mats = [m.name if m else "<NONE>" for m in me.materials]
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        visited = set()
        comps = []
        for f in bm.faces:
            if f.index in visited:
                continue
            comp = []
            stack = [f]
            visited.add(f.index)
            while stack:
                cur = stack.pop()
                comp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            wpts = [mw @ v.co for fc in comp for v in fc.verts]
            mn = Vector((min(p.x for p in wpts), min(p.y for p in wpts), min(p.z for p in wpts)))
            mx = Vector((max(p.x for p in wpts), max(p.y for p in wpts), max(p.z for p in wpts)))
            mat_c = Counter(mats[fc.material_index] if fc.material_index < len(mats) else "<NONE>" for fc in comp)
            comps.append({"mn": mn, "mx": mx, "wpts": wpts, "mat": mat_c.most_common(1)[0][0]})
        bm.free()

        n_c = len(comps)
        parent = list(range(n_c))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb

        CELL = 0.5
        PAD = 0.025
        chash = defaultdict(list)
        for idx, cp in enumerate(comps):
            mn, mx = cp["mn"], cp["mx"]
            for ix in range(int(math.floor((mn.x - PAD) / CELL)), int(math.floor((mx.x + PAD) / CELL)) + 1):
                for iy in range(int(math.floor((mn.y - PAD) / CELL)), int(math.floor((mx.y + PAD) / CELL)) + 1):
                    for iz in range(int(math.floor((mn.z - PAD) / CELL)), int(math.floor((mx.z + PAD) / CELL)) + 1):
                        chash[(ix, iy, iz)].append(idx)

        for ids in chash.values():
            L = len(ids)
            for a in range(L):
                ia = ids[a]
                mna, mxa = comps[ia]["mn"], comps[ia]["mx"]
                for b in range(a + 1, L):
                    ib = ids[b]
                    if find(ia) == find(ib):
                        continue
                    mnb, mxb = comps[ib]["mn"], comps[ib]["mx"]
                    if (mxa.x + PAD >= mnb.x and mxb.x + PAD >= mna.x and
                            mxa.y + PAD >= mnb.y and mxb.y + PAD >= mna.y and
                            mxa.z + PAD >= mnb.z and mxb.z + PAD >= mna.z):
                        union(ia, ib)

        groups = defaultdict(list)
        for idx in range(n_c):
            groups[find(idx)].append(idx)

        for gid, members in groups.items():
            best_d = 1e9
            all_pts = []
            for m_i in members:
                all_pts.extend(comps[m_i]["wpts"])
            step = max(1, len(all_pts) // 120)
            sample_pts = all_pts[::step]
            sample_pts.extend([
                min(all_pts, key=lambda p: p.z),
                max(all_pts, key=lambda p: p.z),
                min(all_pts, key=lambda p: p.x),
                max(all_pts, key=lambda p: p.x),
                min(all_pts, key=lambda p: p.y),
                max(all_pts, key=lambda p: p.y),
            ])
            for p in sample_pts:
                _, _, _, d = support_bvh.find_nearest(p)
                if d is not None and d < best_d:
                    best_d = d
                    if best_d <= 0.018:
                        break
            if best_d > 0.018:
                c = sum(all_pts, Vector((0, 0, 0))) / len(all_pts)
                dxyz = world_to_dxyz(c)
                floating.append({
                    "obj": obj.name,
                    "mat": comps[members[0]]["mat"],
                    "parts": len(members),
                    "gap_mm": round(best_d * 1000.0, 1),
                    "dxyz": [round(dxyz[0], 2), round(dxyz[1], 2), round(dxyz[2], 2)],
                })

    return {
        "furn_objects_checked": [o.name for o in furn_objs],
        "floating_groups_gt_18mm": len(floating),
        "samples": floating[:25],
    }


def check_exterior_glazing(mesh_objs):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    opaque_verts, opaque_tris, opaque_meta = [], [], []
    glass_components = []

    def is_glass_mat(mname):
        ml = mname.lower()
        return "glass" in ml or "glaz" in ml

    for obj in mesh_objs:
        ev = obj.evaluated_get(depsgraph)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        mw = obj.matrix_world
        mats = [m.name if m else "<NONE>" for m in obj.data.materials]
        base = len(opaque_verts)
        wv = [mw @ v.co for v in me.vertices]
        opaque_verts.extend(wv)

        for lt in me.loop_triangles:
            mname = mats[lt.material_index] if 0 <= lt.material_index < len(mats) else "<NONE>"
            if not is_glass_mat(mname):
                i0, i1, i2 = lt.vertices
                opaque_tris.append((base + i0, base + i1, base + i2))
                opaque_meta.append((obj.name, mname))

        if obj.name == "FSTW_Glazing":
            bm = bmesh.new()
            bm.from_mesh(me)
            bm.transform(mw)
            bm.faces.ensure_lookup_table()
            visited = set()
            for f in bm.faces:
                if f.index in visited:
                    continue
                comp = []
                stack = [f]
                visited.add(f.index)
                while stack:
                    cur = stack.pop()
                    comp.append(cur)
                    for e in cur.edges:
                        for nf in e.link_faces:
                            if nf.index not in visited:
                                visited.add(nf.index)
                                stack.append(nf)
                pts = [v.co.copy() for fc in comp for v in fc.verts]
                center = sum(pts, Vector((0, 0, 0))) / len(pts)
                largest = max(comp, key=lambda fc: fc.calc_area())
                n = largest.normal.normalized()
                if abs(n.z) > 0.5:
                    continue
                n = Vector((n.x, n.y, 0.0)).normalized()
                horiz = Vector((-n.y, n.x, 0.0)).normalized()
                up = Vector((0.0, 0.0, 1.0))
                hs = [(p - center).dot(horiz) for p in pts]
                zs = [(p - center).dot(up) for p in pts]
                w_pane = max(hs) - min(hs)
                h_pane = max(zs) - min(zs)
                if w_pane < 0.10 or h_pane < 0.10:
                    continue
                glass_components.append({"center": center, "normal": n, "horiz": horiz, "up": up, "w": w_pane, "h": h_pane})
            bm.free()

        ev.to_mesh_clear()

    opaque_bvh = BVHTree.FromPolygons(opaque_verts, opaque_tris, all_triangles=True)

    blocked, partial = [], []
    for idx, pane in enumerate(glass_components):
        c, n, hvec, uvec, w, h = pane["center"], pane["normal"], pane["horiz"], pane["up"], pane["w"], pane["h"]
        hits_pos, hits_neg = 0, 0
        info_pos, info_neg = [], []
        for fy in (-0.30, 0.0, 0.30):
            for fx in (-0.30, 0.0, 0.30):
                p = c + hvec * (fx * w) + uvec * (fy * h)
                lp, _, ip, dp = opaque_bvh.ray_cast(p + n * 0.08, n, 0.42)
                if lp is not None:
                    hits_pos += 1
                    info_pos.append((opaque_meta[ip][0], opaque_meta[ip][1], round(dp + 0.08, 3)))
                ln, _, in_, dn = opaque_bvh.ray_cast(p - n * 0.08, -n, 0.42)
                if ln is not None:
                    hits_neg += 1
                    info_neg.append((opaque_meta[in_][0], opaque_meta[in_][1], round(dn + 0.08, 3)))
        dxyz = world_to_dxyz(c)
        rec = {"pane_idx": idx, "size": [round(w, 2), round(h, 2)], "dxyz": [round(dxyz[0], 2), round(dxyz[1], 2), round(dxyz[2], 2)], "hits_pos_9": hits_pos, "hits_neg_9": hits_neg, "sample_pos": info_pos[:2], "sample_neg": info_neg[:2]}
        if hits_pos >= 5 or hits_neg >= 5:
            blocked.append(rec)
        elif hits_pos >= 2 or hits_neg >= 2:
            partial.append(rec)

    return {
        "exterior_panes_found": len(glass_components),
        "blocked_panes_count": len(blocked),
        "blocked_samples": blocked[:15],
        "partial_obstruction_count": len(partial),
        "partial_obstruction_samples": partial[:15],
    }


def setup_cycles_metal(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.samples = 36
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.035
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 5
    scene.cycles.transparent_max_bounces = 5

    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0


def setup_nishita_world(scene, sun_elevation_deg=35.0, sun_rotation_deg=210.0, strength=0.28):
    world = bpy.data.worlds.get("ReviewWorldFSTWR02") or bpy.data.worlds.new("ReviewWorldFSTWR02")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_size = math.radians(1.0)
    sky.sun_intensity = 1.0
    sky.sun_elevation = math.radians(sun_elevation_deg)
    sky.sun_rotation = math.radians(sun_rotation_deg)
    sky.altitude = 200.0
    sky.air_density = 1.0
    if hasattr(sky, "aerosol_density"):
        sky.aerosol_density = 1.0
    sky.ozone_density = 1.0
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_review_ground(scene):
    mesh = bpy.data.meshes.new("ReviewGroundMeshFSTW")
    obj = bpy.data.objects.new("ReviewGroundFSTW", mesh)
    scene.collection.objects.link(obj)
    c = dxyz_to_world(4.0, 0.0, -0.02)
    bm = bmesh.new()
    s = 160.0
    v0 = bm.verts.new(c + Vector((-s, -s, 0)))
    v1 = bm.verts.new(c + Vector((s, -s, 0)))
    v2 = bm.verts.new(c + Vector((s, s, 0)))
    v3 = bm.verts.new(c + Vector((-s, s, 0)))
    bm.faces.new((v0, v1, v2, v3))
    bm.to_mesh(mesh)
    bm.free()
    mat = bpy.data.materials.new("ReviewGroundMatFSTW")
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.18, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    mesh.materials.append(mat)
    return obj


def point_camera(cam_obj, pos_dxyz, target_dxyz, lens=28.0):
    pos = dxyz_to_world(*pos_dxyz)
    tgt = dxyz_to_world(*target_dxyz)
    cam_obj.location = pos
    direction = (tgt - pos).normalized()
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 600.0


def render_probes():
    os.makedirs(RENDERS_DIR, exist_ok=True)
    scene = bpy.context.scene
    setup_cycles_metal(scene)
    add_review_ground(scene)

    cam_data = bpy.data.cameras.new("ReviewCamFSTWR02")
    cam_obj = bpy.data.objects.new("ReviewCamFSTWR02", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # 4 Exterior independent probes directly verifying R01-F02, R01-F03, R01-F04
    exterior_shots = [
        ("r02_ext_01_east_courtyard_hero.png", (38.0, -4.0, 6.5), (6.0, 0.0, 10.0), 26.0, 32.0, 225.0, 0.28),
        ("r02_ext_02_west_courtyard_portal.png", (-24.0, -4.0, 5.5), (-6.0, 0.0, 6.5), 28.0, 32.0, 120.0, 0.28),
        ("r02_ext_03_east_entry_sign_macro.png", (15.0, -1.8, 3.0), (5.5, -0.2, 3.6), 34.0, 34.0, 240.0, 0.28),
        ("r02_ext_04_aerial_se_teardrop.png", (52.0, -34.0, 44.0), (8.0, 0.0, 8.0), 34.0, 36.0, 235.0, 0.28),
    ]

    # 8 Interior independent probes directly verifying R01-F05, R01-F06, R01-F07, R01-F08, R01-F09
    interior_shots = [
        ("r02_int_01_east_portal_arch_check.png", (-1.0, 1.5, 2.2), (5.5, 0.0, 2.55), 24.0),
        ("r02_int_02_lobby_sofa_pillows.png", (2.6, -5.2, 1.45), (-0.4, -1.0, 0.85), 26.0),
        ("r02_int_03_laundry_door_props.png", (-4.2, -19.2, 1.75), (-0.5, -14.5, 1.25), 22.0),
        ("r02_int_04_ada_restroom_probe.png", (1.6, 12.2, 1.55), (4.3, 8.8, 1.10), 20.0),
        ("r02_int_05_2f_north_enclosed_suites.png", (5.5, 24.5, 5.35), (7.0, 35.5, 4.95), 20.0),
        ("r02_int_06_2f_suite_ensuite_door.png", (13.6, 20.2, 5.25), (11.0, 23.2, 4.75), 20.0),
        ("r02_int_07_stairwell_rails_walls.png", (1.5, 14.4, 5.55), (4.2, 17.5, 4.80), 22.0),
        ("r02_int_08_2f_south_reading_alcove.png", (1.5, -9.2, 5.25), (4.5, -11.8, 4.75), 20.0),
    ]

    rendered = []
    for fname, pos, tgt, lens, elev, rot, w_str in exterior_shots:
        out_path = os.path.join(RENDERS_DIR, fname)
        setup_nishita_world(scene, sun_elevation_deg=elev, sun_rotation_deg=rot, strength=w_str)
        point_camera(cam_obj, pos, tgt, lens=lens)
        scene.render.filepath = out_path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"[R02 PROBE] {fname} ({time.time() - t0:.1f}s)")
        rendered.append(out_path)

    setup_nishita_world(scene, sun_elevation_deg=32.0, sun_rotation_deg=210.0, strength=0.22)
    scene.cycles.samples = 28
    scene.cycles.adaptive_threshold = 0.045
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 4
    for fname, pos, tgt, lens in interior_shots:
        out_path = os.path.join(RENDERS_DIR, fname)
        point_camera(cam_obj, pos, tgt, lens=lens)
        scene.render.filepath = out_path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"[R02 PROBE] {fname} ({time.time() - t0:.1f}s)")
        rendered.append(out_path)

    return rendered


def inspect_scene():
    sha = sha256_file(ASSET_PATH)

    with open(MANIFEST_PATH) as f:
        mdata = json.load(f)
    entries = mdata.get("assets", [])
    manifest_entry = next((e for e in entries if isinstance(e, dict) and e.get("id") == "massing_first_street_towers_west_fstw_b6c3bbe"), None)

    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)

    scenes = [s.name for s in bpy.data.scenes]
    scene = bpy.context.scene
    top_cols = [c.name for c in scene.collection.children]
    all_cols = [c.name for c in bpy.data.collections]

    root = bpy.data.objects.get(EXPECTED_ROOT)
    root_ok = False
    root_info = None
    if root and root.type == "EMPTY":
        loc, rot, scl = list(root.location), list(root.rotation_euler), list(root.scale)
        root_ok = (
            all(abs(x) < 1e-6 for x in loc)
            and all(abs(x) < 1e-6 for x in rot)
            and all(abs(x - 1.0) < 1e-6 for x in scl)
            and root.parent is None
        )
        root_info = {"name": root.name, "loc": loc, "rot": rot, "scale": scl, "parent": None if root.parent is None else root.parent.name}

    stray_objects, unparented_objects, cameras, font_objects, bad_visible_lights = [], [], [], [], []
    mesh_objs = []
    light_count = 0
    total_verts, total_polys = 0, 0
    fste_leaks = []

    col = bpy.data.collections.get(EXPECTED_COLLECTION)
    col_objs = set(col.all_objects) if col else set()

    for obj in bpy.data.objects:
        if "fste" in obj.name.lower():
            fste_leaks.append(f"obj:{obj.name}")
        if obj not in col_objs:
            stray_objects.append(obj.name)
        if obj != root and obj.parent != root:
            unparented_objects.append({"name": obj.name, "parent": obj.parent.name if obj.parent else None})
        if obj.type == "CAMERA":
            cameras.append(obj.name)
        elif obj.type == "FONT":
            font_objects.append(obj.name)
        elif obj.type == "LIGHT":
            light_count += 1
            if obj.visible_camera or obj.visible_glossy or obj.visible_transmission or obj.data.type not in ("AREA", "POINT"):
                bad_visible_lights.append({"name": obj.name, "type": obj.data.type})
        elif obj.type == "MESH":
            mesh_objs.append(obj)
            total_verts += len(obj.data.vertices)
            total_polys += len(obj.data.polygons)

    for m in bpy.data.materials:
        if "fste" in m.name.lower():
            fste_leaks.append(f"mat:{m.name}")
    for im in bpy.data.images:
        if "fste" in im.name.lower():
            fste_leaks.append(f"img:{im.name}")

    font_datablocks = [f.name for f in bpy.data.fonts if f.name != "Bfont Regular"]
    external_fonts = [f.name for f in bpy.data.fonts if f.filepath and f.filepath != "<builtin>" and not f.packed_file]
    unpacked_images = [img.name for img in bpy.data.images if img.source == "FILE" and not img.packed_file]
    packed_images = [{"name": img.name, "size": list(img.size)} for img in bpy.data.images if img.packed_file]
    external_libs = [lib.filepath for lib in bpy.data.libraries]

    depsgraph = bpy.context.evaluated_depsgraph_get()
    xs, ys, zs = [], [], []
    for obj in mesh_objs:
        ev = obj.evaluated_get(depsgraph)
        me = ev.to_mesh()
        mw = obj.matrix_world
        for v in me.vertices:
            w = mw @ v.co
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
        ev.to_mesh_clear()

    bounds_world = {
        "x": [round(min(xs), 4), round(max(xs), 4)],
        "y": [round(min(ys), 4), round(max(ys), 4)],
        "z": [round(min(zs), 4), round(max(zs), 4)],
        "size": [round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4), round(max(zs) - min(zs), 4)],
    }

    flat_mats, bump_mats, no_bump_mats = [], [], []
    for mat in bpy.data.materials:
        nt = mat.node_tree
        nodes = [n.type for n in nt.nodes] if nt else []
        has_tex = any(t in nodes for t in ("TEX_IMAGE", "TEX_BRICK", "TEX_NOISE", "TEX_WAVE", "TEX_VORONOI", "TEX_CHECKER", "TEX_MUSGRAVE"))
        has_bump = any(t in nodes for t in ("BUMP", "NORMAL_MAP", "DISPLACEMENT"))
        if not has_tex and len(nodes) <= 2:
            flat_mats.append(mat.name)
        if has_bump:
            bump_mats.append(mat.name)
        else:
            no_bump_mats.append(mat.name)

    sat_report = run_sat_coplanar_audit(mesh_objs, tolerances=(0.004, 0.006))
    normals_report = check_normals_centroid(mesh_objs)
    floating_report = check_floating_furnishings(mesh_objs)
    glazing_report = check_exterior_glazing(mesh_objs)
    rendered_paths = render_probes()

    report = {
        "review_round": "review_r02",
        "asset_path": ASSET_PATH,
        "sha256": sha,
        "sha256_matches_expected": (sha == EXPECTED_SHA),
        "contract": {
            "scenes": scenes,
            "scene_ok": scenes == [EXPECTED_SCENE],
            "sole_collection_ok": (top_cols == [EXPECTED_COLLECTION] and all_cols == [EXPECTED_COLLECTION]),
            "root_empty": root_info,
            "root_ok": root_ok,
            "stray_objects": stray_objects,
            "unparented_objects": unparented_objects,
            "cameras": cameras,
            "font_objects": font_objects,
            "font_datablocks": font_datablocks,
            "external_fonts": external_fonts,
            "unpacked_images": unpacked_images,
            "packed_images": packed_images,
            "external_libraries": external_libs,
            "bad_visible_lights": bad_visible_lights,
            "fste_leaks": fste_leaks,
            "light_count": light_count,
            "mesh_count": len(mesh_objs),
            "mesh_names": [o.name for o in mesh_objs],
            "total_verts": total_verts,
            "total_polys": total_polys,
        },
        "bounds_world_m": bounds_world,
        "manifest_bounds_world_m": manifest_entry.get("bounds_world_m") if manifest_entry else None,
        "materials_summary": {
            "total_materials": len(bpy.data.materials),
            "flat_2node_untextured_count": len(flat_mats),
            "flat_2node_untextured": flat_mats,
            "materials_with_bump_count": len(bump_mats),
            "materials_without_bump": no_bump_mats,
        },
        "sat_coplanar_audit": sat_report,
        "normals_centroid_audit": normals_report,
        "floating_furnishings_audit": floating_report,
        "exterior_glazing_audit": glazing_report,
        "probe_renders": rendered_paths,
    }

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"Wrote review_r02 inspection report to {REPORT_PATH}")
    return report


if __name__ == "__main__":
    rep = inspect_scene()
    print("=== FSTW REVIEW R02 INDEPENDENT SUMMARY ===")
    print("SHA match:", rep["sha256_matches_expected"])
    print("Contract:", {k: rep["contract"][k] for k in ["scene_ok", "sole_collection_ok", "root_ok", "stray_objects", "unparented_objects", "cameras", "font_objects", "font_datablocks", "unpacked_images", "external_libraries", "bad_visible_lights", "fste_leaks", "light_count", "mesh_count", "total_polys"]})
    print("Materials:", {k: rep["materials_summary"][k] for k in ["total_materials", "flat_2node_untextured_count", "materials_with_bump_count"]})
    for tol in ("4mm", "6mm"):
        r = rep["sat_coplanar_audit"]["results"][tol]
        print(f"SAT {tol}: diff_mat sameN={r['diff_mat']['same_normal_count']} oppN={r['diff_mat']['opp_normal_count']} | cross_obj sameN={r['cross_obj_same_mat']['same_normal_count']} oppN={r['cross_obj_same_mat']['opp_normal_count']} | same_obj sameN={r['same_obj_same_mat']['same_normal_count']} oppN={r['same_obj_same_mat']['opp_normal_count']}")
    print("Normals inverted:", {k: v["closed_inverted"] for k, v in rep["normals_centroid_audit"].items()})
    print("Floating furn >18mm:", rep["floating_furnishings_audit"]["floating_groups_gt_18mm"], rep["floating_furnishings_audit"]["samples"][:5])
    print("Glazing:", {k: rep["exterior_glazing_audit"][k] for k in ["exterior_panes_found", "blocked_panes_count", "partial_obstruction_count"]})
    print(f"Rendered {len(rep['probe_renders'])} independent r02 probe PNGs.")
