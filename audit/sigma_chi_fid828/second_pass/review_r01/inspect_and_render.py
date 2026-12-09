import bpy
import bmesh
import os
import sys
import json
import math
import hashlib
from collections import defaultdict
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ASSET_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_sigma_chi_fid828.blend"
BASELINE_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_sigma_chi_fid828/second_pass/baseline/baseline.blend"
MANIFEST_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/manifest.json"
METADATA_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_sigma_chi_fid828/second_pass/revision_r01/metadata.json"
EXPECTED_SHA256 = "68b47fa1af80c161a0c08cc2e65f55b0aa66f6b2098ce9a4c52b9d616426ac56"

OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_sigma_chi_fid828/second_pass/review_r01"
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")
os.makedirs(RENDERS_DIR, exist_ok=True)

# Exact 6 CCW footprint vertices (campus world XY)
FOOTPRINT_CCW = [
    (874.5032, -251.4737),  # 0 NW
    (861.3872, -278.1862),  # 1 SW
    (874.4370, -283.9963),  # 2 SE main
    (883.9357, -264.1866),  # 3 courtyard inner corner
    (896.2358, -269.4694),  # 4 SE cross-wing
    (899.8546, -261.8155),  # 5 NE cross-wing
]

ORIGIN = Vector((FOOTPRINT_CCW[1][0], FOOTPRINT_CCW[1][1], 0.0))
V_DIR = (Vector((FOOTPRINT_CCW[0][0], FOOTPRINT_CCW[0][1], 0.0)) - ORIGIN).normalized()
U_DIR = Vector((V_DIR.y, -V_DIR.x, 0.0)).normalized()

def uvz_to_world(u, v, z):
    return ORIGIN + U_DIR * u + V_DIR * v + Vector((0.0, 0.0, z))

def world_to_uvz(p):
    d = p - ORIGIN
    return (d.dot(U_DIR), d.dot(V_DIR), p.z)

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def point_in_poly_2d(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-18) + xi):
            inside = not inside
        j = i
    return inside

def dist_to_segment_2d(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    c1 = vx * wx + vy * wy
    if c1 <= 0.0:
        return math.hypot(px - ax, py - ay)
    c2 = vx * vx + vy * vy
    if c2 <= c1:
        return math.hypot(px - bx, py - by)
    t = c1 / c2
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))

def signed_dist_poly_2d(x, y, poly):
    """Negative inside, positive outside."""
    n = len(poly)
    md = min(dist_to_segment_2d(x, y, poly[i][0], poly[i][1], poly[(i + 1) % n][0], poly[(i + 1) % n][1]) for i in range(n))
    return -md if point_in_poly_2d(x, y, poly) else md

def clip_poly_2d(subject, clip):
    """Sutherland-Hodgman clip of 2D convex polygon subject against CCW convex clip polygon."""
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-12
    def intersect(p1, p2, a, b):
        x1, y1 = p1
        x2, y2 = p2
        x3, y3 = a
        x4, y4 = b
        denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(denom) < 1e-15:
            return p2
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))

    output = list(subject)
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        inp = output
        output = []
        if not inp:
            break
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
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return abs(a) * 0.5

def ensure_ccw(tri):
    (x0, y0), (x1, y1), (x2, y2) = tri
    if (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0) < 0:
        return [tri[0], tri[2], tri[1]]
    return list(tri)

def run_sat_coplanar_audit(mesh_objs, eps_list=(0.004, 0.006), min_area=1e-5):
    """
    True tangent-plane triangulated SAT coplanar overlap audit across ALL THREE categories:
      1. diff_material (cross-object or same-object)
      2. cross_object_same_material
      3. same_object_same_material (excluding triangles sharing a vertex index)
    Reports both same-facing (dot > 0.999) and opposite-facing (dot < -0.999).
    """
    tris = []  # list of dicts
    bvh_verts = []
    bvh_polys = []

    for obj in mesh_objs:
        me = obj.data
        me.calc_loop_triangles()
        mw = obj.matrix_world
        mats = [m.name if m else "<NONE>" for m in me.materials]
        world_verts = [mw @ v.co for v in me.vertices]

        for lt in me.loop_triangles:
            vi0, vi1, vi2 = lt.vertices
            p0, p1, p2 = world_verts[vi0], world_verts[vi1], world_verts[vi2]
            e1 = p1 - p0
            e2 = p2 - p0
            cr = e1.cross(e2)
            area = 0.5 * cr.length
            if area < 1e-7:
                continue
            n = cr.normalized()
            d = n.dot(p0)
            mat_name = mats[lt.material_index] if 0 <= lt.material_index < len(mats) else "<NONE>"
            idx = len(tris)
            mn = Vector((min(p0.x, p1.x, p2.x), min(p0.y, p1.y, p2.y), min(p0.z, p1.z, p2.z)))
            mx = Vector((max(p0.x, p1.x, p2.x), max(p0.y, p1.y, p2.y), max(p0.z, p1.z, p2.z)))
            tris.append({
                "idx": idx,
                "obj": obj.name,
                "mat": mat_name,
                "vids": (vi0, vi1, vi2),
                "pts": (p0, p1, p2),
                "n": n,
                "d": d,
                "area": area,
                "mn": mn,
                "mx": mx,
                "center": (p0 + p1 + p2) / 3.0,
            })

    # Fast exact broadphase: canonicalize normal (unsigned), bucket by quantized normal
    # with step 0.04 (> sin(2 deg) = 0.0349), and sweep-and-prune by AABB X inside matching normal buckets.
    max_eps = max(eps_list)
    cos_thresh = math.cos(math.radians(2.0))  # 0.99939
    q_step = 0.04
    nbuckets = defaultdict(list)

    def canon_normal(n):
        if n.x < -1e-6 or (abs(n.x) <= 1e-6 and (n.y < -1e-6 or (abs(n.y) <= 1e-6 and n.z < 0))):
            return -n
        return n

    for t in tris:
        cn = canon_normal(t["n"])
        t["cn"] = cn
        t["cd"] = cn.dot(t["pts"][0])
        key = (int(round(cn.x / q_step)), int(round(cn.y / q_step)), int(round(cn.z / q_step)))
        nbuckets[key].append(t["idx"])

    results = {}
    for eps in eps_list:
        key = f"{int(round(eps * 1000))}mm"
        results[key] = {
            "diff_mat_same_facing": 0,
            "diff_mat_opp_facing": 0,
            "cross_obj_same_mat_same_facing": 0,
            "cross_obj_same_mat_opp_facing": 0,
            "same_obj_same_mat_same_facing": 0,
            "same_obj_same_mat_opp_facing": 0,
            "samples": {
                "diff_mat": [],
                "cross_obj_same_mat": [],
                "same_obj_same_mat": [],
            },
        }

    def test_pair(i, j):
        ti = tris[i]
        tj = tris[j]

        # Skip topologically adjacent triangles in same object (sharing any vertex index)
        same_obj = (ti["obj"] == tj["obj"])
        if same_obj:
            v0, v1, v2 = ti["vids"]
            u0, u1, u2 = tj["vids"]
            if v0 == u0 or v0 == u1 or v0 == u2 or v1 == u0 or v1 == u1 or v1 == u2 or v2 == u0 or v2 == u1 or v2 == u2:
                return

        dot = ti["n"].dot(tj["n"])
        if abs(dot) < cos_thresh:
            return
        same_facing = dot > 0.0

        # Plane distance
        ni, di = ti["n"], ti["d"]
        nj, dj = tj["n"], tj["d"]
        max_dist = max(
            abs(ni.dot(tj["pts"][0]) - di),
            abs(ni.dot(tj["pts"][1]) - di),
            abs(ni.dot(tj["pts"][2]) - di),
            abs(nj.dot(ti["pts"][0]) - dj),
            abs(nj.dot(ti["pts"][1]) - dj),
            abs(nj.dot(ti["pts"][2]) - dj),
        )
        if max_dist > max_eps:
            return

        # Build tangent plane 2D basis from ni
        ref = Vector((1.0, 0.0, 0.0)) if abs(ni.x) < 0.8 else Vector((0.0, 1.0, 0.0))
        bx = ni.cross(ref).normalized()
        by = ni.cross(bx).normalized()
        p0 = ti["pts"][0]
        tri_i_2d = ensure_ccw([((p - p0).dot(bx), (p - p0).dot(by)) for p in ti["pts"]])
        tri_j_2d = ensure_ccw([((p - p0).dot(bx), (p - p0).dot(by)) for p in tj["pts"]])

        clipped = clip_poly_2d(tri_j_2d, tri_i_2d)
        ov_area = poly_area_2d(clipped)
        if ov_area < min_area:
            return

        same_mat = (ti["mat"] == tj["mat"])
        if not same_mat:
            cat = "diff_mat"
        elif not same_obj:
            cat = "cross_obj_same_mat"
        else:
            cat = "same_obj_same_mat"

        c_mid = 0.5 * (ti["center"] + tj["center"])
        uvz = world_to_uvz(c_mid)
        rec = {
            "obj_a": ti["obj"],
            "mat_a": ti["mat"],
            "obj_b": tj["obj"],
            "mat_b": tj["mat"],
            "same_facing": same_facing,
            "plane_dist_mm": round(max_dist * 1000.0, 3),
            "overlap_area_m2": round(ov_area, 5),
            "center_uvz": [round(x, 3) for x in uvz],
            "center_world": [round(c_mid.x, 3), round(c_mid.y, 3), round(c_mid.z, 3)],
        }

        for eps in eps_list:
            if max_dist <= eps:
                key = f"{int(round(eps * 1000))}mm"
                suf = "same_facing" if same_facing else "opp_facing"
                results[key][f"{cat}_{suf}"] += 1
                if same_facing:
                    gkey = f"{ti['obj']}:{ti['mat']} <-> {tj['obj']}:{tj['mat']}"
                    results[key].setdefault(f"{cat}_same_facing_by_pair", defaultdict(int))[gkey] += 1
                    if len(results[key]["samples"][cat]) < 25:
                        results[key]["samples"][cat].append(rec)

    # Sort each normal bucket by plane offset cd (within a single quantized normal bucket,
    # triangles can also have small angle differences up to ~4 deg, so we sort by mn.x for exact AABB sweep)
    # Better: within same bucket, sweep on cd (with generous margin 0.25m for up to 2deg tilt over 7m) AND AABB check!
    # Wait: even simpler & 100% exact without any tilt margin assumption: sweep-and-prune on mn.x / mx.x!
    for k in nbuckets:
        nbuckets[k].sort(key=lambda idx: tris[idx]["mn"].x)

    bucket_keys = sorted(nbuckets.keys())
    bucket_set = set(bucket_keys)

    def sweep_same_bucket(idxs):
        n = len(idxs)
        for a in range(n):
            ia = idxs[a]
            ta = tris[ia]
            amx = ta["mx"].x + max_eps
            amy0, amy1 = ta["mn"].y - max_eps, ta["mx"].y + max_eps
            amz0, amz1 = ta["mn"].z - max_eps, ta["mx"].z + max_eps
            for b in range(a + 1, n):
                ib = idxs[b]
                tb = tris[ib]
                if tb["mn"].x > amx:
                    break
                if tb["mx"].y < amy0 or tb["mn"].y > amy1 or tb["mx"].z < amz0 or tb["mn"].z > amz1:
                    continue
                test_pair(ia, ib)

    def sweep_two_buckets(idxs_a, idxs_b):
        nb = len(idxs_b)
        if nb == 0:
            return
        # Precompute prefix max of mx.x so advancing b_start is 100% exact
        pref_mx = [0.0] * nb
        cur = -1e18
        for k, ib in enumerate(idxs_b):
            mxv = tris[ib]["mx"].x
            if mxv > cur:
                cur = mxv
            pref_mx[k] = cur
        b_start = 0
        for ia in idxs_a:
            ta = tris[ia]
            amn_x = ta["mn"].x - max_eps
            amx_x = ta["mx"].x + max_eps
            amy0, amy1 = ta["mn"].y - max_eps, ta["mx"].y + max_eps
            amz0, amz1 = ta["mn"].z - max_eps, ta["mx"].z + max_eps
            while b_start < nb and pref_mx[b_start] < amn_x:
                b_start += 1
            for b in range(b_start, nb):
                ib = idxs_b[b]
                tb = tris[ib]
                if tb["mn"].x > amx_x:
                    break
                if tb["mx"].x < amn_x or tb["mx"].y < amy0 or tb["mn"].y > amy1 or tb["mx"].z < amz0 or tb["mn"].z > amz1:
                    continue
                test_pair(ia, ib)

    # Also handle sign-flip boundary near x=0 (where cn could flip across (-0.01, y, z) vs (+0.01, -y, -z))
    tested_bucket_pairs = set()
    for k in bucket_keys:
        sweep_same_bucket(nbuckets[k])
        kx, ky, kz = k
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if dx == 0 and dy == 0 and dz == 0:
                        continue
                    nk = (kx + dx, ky + dy, kz + dz)
                    for cand in (nk, (-nk[0], -nk[1], -nk[2])):
                        if cand in bucket_set and cand != k:
                            bp = (k, cand) if k < cand else (cand, k)
                            if bp not in tested_bucket_pairs:
                                tested_bucket_pairs.add(bp)
                                sweep_two_buckets(nbuckets[bp[0]], nbuckets[bp[1]])

    # Convert defaultdicts to sorted dicts for JSON
    for eps in eps_list:
        key = f"{int(round(eps * 1000))}mm"
        for cat in ("diff_mat", "cross_obj_same_mat", "same_obj_same_mat"):
            dk = f"{cat}_same_facing_by_pair"
            if dk in results[key]:
                results[key][dk] = dict(sorted(results[key][dk].items(), key=lambda kv: -kv[1]))

    return len(tris), results

def inspect_baseline():
    bpy.ops.wm.open_mainfile(filepath=BASELINE_PATH)
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    footprint_verts = []
    for o in bpy.data.objects:
        if o.type == "MESH":
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c)
                for k in range(3):
                    mn[k] = min(mn[k], w[k])
                    mx[k] = max(mx[k], w[k])
            if o.name == "SigmaChi_GIS_Footprint_Walls":
                zs = sorted(set(round((o.matrix_world @ v.co).z, 3) for v in o.data.vertices))
                base_xy = []
                for v in o.data.vertices:
                    w = o.matrix_world @ v.co
                    if abs(w.z) < 0.05:
                        pt = (round(w.x, 4), round(w.y, 4))
                        if pt not in base_xy:
                            base_xy.append(pt)
                footprint_verts = base_xy
    return {
        "bounds_min": [round(x, 4) for x in mn],
        "bounds_max": [round(x, 4) for x in mx],
        "size_m": [round(mx[k] - mn[k], 4) for k in range(3)],
        "gis_wall_base_xy_count": len(footprint_verts),
        "gis_wall_base_xy": footprint_verts,
    }

def check_glazing_blockage(mesh_objs):
    """Independent 3x3 raycast grid both outward and inward on every connected glass pane."""
    glass_obj = bpy.data.objects.get("Ext_Glass")
    if not glass_obj:
        return {"error": "Ext_Glass not found"}

    # Build BVH for all non-glass meshes (keeping per-face object & material)
    all_verts = []
    all_polys = []
    poly_meta = []  # (obj_name, mat_name)
    for o in mesh_objs:
        if o.name == "Ext_Glass":
            continue
        me = o.data
        mw = o.matrix_world
        mats = [m.name if m else "<NONE>" for m in me.materials]
        base = len(all_verts)
        for v in me.vertices:
            all_verts.append(mw @ v.co)
        for p in me.polygons:
            all_polys.append(tuple(base + vi for vi in p.vertices))
            mname = mats[p.material_index] if 0 <= p.material_index < len(mats) else "<NONE>"
            poly_meta.append((o.name, mname))

    bvh = BVHTree.FromPolygons(all_verts, all_polys)

    # Group Ext_Glass polygons by connected components (each pane)
    bm = bmesh.new()
    bm.from_mesh(glass_obj.data)
    bm.faces.ensure_lookup_table()
    visited = set()
    panes = []
    mw = glass_obj.matrix_world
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
        # Compute pane bounding box in tangent frame
        pts = [mw @ v.co for cf in comp for v in cf.verts]
        center = sum(pts, Vector((0, 0, 0))) / len(pts)
        # Average face normal (largest face)
        lf = max(comp, key=lambda x: x.calc_area())
        n = (mw.to_3x3() @ lf.normal).normalized()
        # Orient n outward: test point center + 0.35*n vs center - 0.35*n against footprint polygon
        p_plus = center + n * 0.35
        p_minus = center - n * 0.35
        d_plus = signed_dist_poly_2d(p_plus.x, p_plus.y, FOOTPRINT_CCW)
        d_minus = signed_dist_poly_2d(p_minus.x, p_minus.y, FOOTPRINT_CCW)
        if d_minus > d_plus:
            n = -n
        # Compute tangent basis
        up = Vector((0, 0, 1))
        if abs(n.dot(up)) > 0.9:
            up = Vector((1, 0, 0))
        tx = n.cross(up).normalized()
        ty = tx.cross(n).normalized()
        us = [(p - center).dot(tx) for p in pts]
        vs = [(p - center).dot(ty) for p in pts]
        u_min, u_max = min(us), max(us)
        v_min, v_max = min(vs), max(vs)
        w = u_max - u_min
        h = v_max - v_min
        panes.append((center, n, tx, ty, w, h, len(comp)))
    bm.free()

    blocked_inward = []
    blocked_outward = []
    for idx, (c, n, tx, ty, w, h, nf) in enumerate(panes):
        # 3x3 interior sample grid (25%, 50%, 75%)
        in_hits = []
        out_hits = []
        for su in (-0.25, 0.0, 0.25):
            for sv in (-0.25, 0.0, 0.25):
                pt = c + tx * (su * w) + ty * (sv * h)
                # Outward ray: start 0.04m outside glass, check up to 0.50m (ignore mullions which are at glass plane +/- 0.03m)
                hit_o = bvh.ray_cast(pt + n * 0.05, n, 0.60)
                if hit_o[0] is not None:
                    oname, mname = poly_meta[hit_o[2]]
                    # Ignore porch roof overhang/posts if > 0.30m? Report all hits < 0.45m
                    if hit_o[3] < 0.45:
                        out_hits.append((oname, mname, round(hit_o[3] + 0.05, 3)))
                # Inward ray: start 0.05m inside glass, check up to 0.65m into room
                hit_i = bvh.ray_cast(pt - n * 0.05, -n, 0.65)
                if hit_i[0] is not None:
                    oname, mname = poly_meta[hit_i[2]]
                    in_hits.append((oname, mname, round(hit_i[3] + 0.05, 3)))

        uvz = [round(x, 2) for x in world_to_uvz(c)]
        if len(in_hits) >= 2:  # >= 2 of 9 sample rays blocked
            blocked_inward.append({
                "pane_idx": idx,
                "uvz": uvz,
                "size_wh": [round(w, 2), round(h, 2)],
                "rays_hit": len(in_hits),
                "sample_hits": in_hits[:4],
            })
        if len(out_hits) >= 2:
            blocked_outward.append({
                "pane_idx": idx,
                "uvz": uvz,
                "size_wh": [round(w, 2), round(h, 2)],
                "rays_hit": len(out_hits),
                "sample_hits": out_hits[:4],
            })

    return {
        "total_glass_panes": len(panes),
        "blocked_inward_count": len(blocked_inward),
        "blocked_outward_count": len(blocked_outward),
        "blocked_inward": blocked_inward,
        "blocked_outward": blocked_outward,
    }

def check_interior_protrusions():
    """Check EVERY vertex of Int_Structure & Int_Furnishings against 2D footprint AND exterior roof/shell envelope."""
    # Build exterior BVH from Ext_Shell + Ext_Roof
    ext_verts = []
    ext_polys = []
    for name in ("Ext_Shell", "Ext_Roof"):
        o = bpy.data.objects.get(name)
        if not o:
            continue
        mw = o.matrix_world
        base = len(ext_verts)
        for v in o.data.vertices:
            ext_verts.append(mw @ v.co)
        for p in o.data.polygons:
            ext_polys.append(tuple(base + vi for vi in p.vertices))
    ext_bvh = BVHTree.FromPolygons(ext_verts, ext_polys)

    protrusions_xy = []
    protrusions_roof = []
    below_floor1 = []
    for name in ("Int_Structure", "Int_Furnishings"):
        o = bpy.data.objects.get(name)
        if not o:
            continue
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            sd = signed_dist_poly_2d(w.x, w.y, FOOTPRINT_CCW)
            if sd > 0.005:  # outside exterior wall plane by > 5mm
                protrusions_xy.append({
                    "obj": name,
                    "outside_m": round(sd, 4),
                    "uvz": [round(x, 3) for x in world_to_uvz(w)],
                })
            # Check above roof: raycast straight UP from vertex + 2mm; if NO roof/shell hit above, vertex is OUTSIDE/ABOVE roof!
            hit_up = ext_bvh.ray_cast(w + Vector((0, 0, 0.002)), Vector((0, 0, 1)), 20.0)
            if hit_up[0] is None:
                protrusions_roof.append({
                    "obj": name,
                    "uvz": [round(x, 3) for x in world_to_uvz(w)],
                })
            if w.z < 0.54:
                below_floor1.append({
                    "obj": name,
                    "z": round(w.z, 4),
                    "uvz": [round(x, 3) for x in world_to_uvz(w)],
                })

    return {
        "xy_outside_footprint_verts": len(protrusions_xy),
        "xy_samples": protrusions_xy[:15],
        "above_roof_envelope_verts": len(protrusions_roof),
        "roof_samples": protrusions_roof[:15],
        "below_floor1_slab_verts": len(below_floor1),
        "below_floor1_min_z": min((x["z"] for x in below_floor1), default=None),
        "below_floor1_samples": below_floor1[:15],
    }

def check_3f_ceiling_and_lights():
    """Check 3F ceiling slope/flatness and verify every light is inside enclosed room below ceiling."""
    st = bpy.data.objects["Int_Structure"]
    sloped_ceilings = 0
    flat_ceilings_3f = []
    for p in st.data.polygons:
        m = st.data.materials[p.material_index].name
        if m == "SC_PlasterCeiling" and p.center.z > 9.0:
            if abs(p.normal.z) < 0.95:
                sloped_ceilings += 1
            else:
                flat_ceilings_3f.append(round(p.center.z, 3))

    # Build BVH of Int_Structure + Ext_Roof to test lights
    verts, polys, pmeta = [], [], []
    for oname in ("Int_Structure", "Ext_Roof", "Ext_Shell"):
        o = bpy.data.objects[oname]
        mw = o.matrix_world
        mats = [m.name if m else "" for m in o.data.materials]
        base = len(verts)
        for v in o.data.vertices:
            verts.append(mw @ v.co)
        for p in o.data.polygons:
            polys.append(tuple(base + vi for vi in p.vertices))
            pmeta.append((oname, mats[p.material_index]))
    bvh = BVHTree.FromPolygons(verts, polys)

    light_issues = []
    for o in bpy.data.objects:
        if o.type != "LIGHT":
            continue
        loc = o.matrix_world.translation
        # Cast UP to find ceiling/roof
        hu = bvh.ray_cast(loc, Vector((0, 0, 1)), 15.0)
        hd = bvh.ray_cast(loc, Vector((0, 0, -1)), 5.0)
        up_info = (pmeta[hu[2]], round(hu[3], 3)) if hu[0] else None
        dn_info = (pmeta[hd[2]], round(hd[3], 3)) if hd[0] else None
        if hu[0] is None:
            light_issues.append({"light": o.name, "issue": "no_roof_above", "uvz": [round(x, 2) for x in world_to_uvz(loc)]})
        elif pmeta[hu[2]][0] == "Ext_Roof":
            light_issues.append({"light": o.name, "issue": "hits_ext_roof_no_plaster_ceiling", "dist": round(hu[3], 3), "uvz": [round(x, 2) for x in world_to_uvz(loc)]})
        elif hu[3] < 0.02:
            light_issues.append({"light": o.name, "issue": "embedded_in_ceiling", "dist": round(hu[3], 3), "hit": pmeta[hu[2]]})

    # Check if 3F rear stairwell has a light
    has_3f_rstair_light = any("3F" in o.name and "RStair" in o.name for o in bpy.data.objects if o.type == "LIGHT")

    return {
        "sloped_3f_ceiling_polys": sloped_ceilings,
        "flat_3f_ceiling_z_values": sorted(set(flat_ceilings_3f)),
        "light_placement_issues": light_issues,
        "has_3f_rear_stair_light": has_3f_rstair_light,
    }

def check_interior_exposed_brick_or_slate():
    """Raycast from all interior light positions in 26 directions to check if SC_Brick or SC_SlateRoof is visible indoors."""
    verts, polys, pmeta = [], [], []
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name == "Ext_Glass":
            continue
        mw = o.matrix_world
        mats = [m.name if m else "" for m in o.data.materials]
        base = len(verts)
        for v in o.data.vertices:
            verts.append(mw @ v.co)
        for p in o.data.polygons:
            polys.append(tuple(base + vi for vi in p.vertices))
            pmeta.append((o.name, mats[p.material_index]))
    bvh = BVHTree.FromPolygons(verts, polys)

    dirs = []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if dx == 0 and dy == 0 and dz == 0:
                    continue
                dirs.append(Vector((dx, dy, dz)).normalized())

    exposed_hits = []
    for o in bpy.data.objects:
        if o.type != "LIGHT":
            continue
        loc = o.matrix_world.translation - Vector((0, 0, 0.8))  # eye level below light
        for d in dirs:
            h = bvh.ray_cast(loc, d, 12.0)
            if h[0] is not None:
                oname, mname = pmeta[h[2]]
                if mname in ("SC_Brick", "SC_SlateRoof", "SC_Stucco"):
                    # Only flag if hit point is INSIDE the building footprint (not looking out a window onto another wing)
                    sd = signed_dist_poly_2d(h[0].x, h[0].y, FOOTPRINT_CCW)
                    if sd < -0.05:
                        exposed_hits.append({
                            "from_light": o.name,
                            "hit_obj": oname,
                            "hit_mat": mname,
                            "dist": round(h[3], 3),
                            "hit_uvz": [round(x, 2) for x in world_to_uvz(h[0])],
                        })
    return {
        "exposed_exterior_material_hits": len(exposed_hits),
        "samples": exposed_hits[:20],
    }

def check_materials():
    """Inspect material settings for PBR realism issues (metallic, roughness, textures)."""
    info = {}
    for m in bpy.data.materials:
        entry = {"use_nodes": m.use_nodes}
        if m.use_nodes and m.node_tree:
            bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf:
                entry["metallic"] = round(bsdf.inputs["Metallic"].default_value, 3) if not bsdf.inputs["Metallic"].is_linked else "linked"
                entry["roughness"] = round(bsdf.inputs["Roughness"].default_value, 3) if not bsdf.inputs["Roughness"].is_linked else "linked"
                bc = bsdf.inputs["Base Color"]
                entry["base_color"] = [round(x, 3) for x in bc.default_value[:3]] if not bc.is_linked else "linked"
                entry["has_bump_or_normal"] = bsdf.inputs["Normal"].is_linked
                if "Transmission Weight" in bsdf.inputs:
                    entry["transmission"] = round(bsdf.inputs["Transmission Weight"].default_value, 3)
                if "IOR" in bsdf.inputs:
                    entry["ior"] = round(bsdf.inputs["IOR"].default_value, 3)
        info[m.name] = entry
    return info

def setup_cycles_metal_and_world(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.refresh_devices()
    try:
        prefs.compute_device_type = "METAL"
    except Exception:
        pass
    for d in prefs.devices:
        d.use = True
    scene.cycles.device = "GPU"
    scene.cycles.samples = 40
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6

    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Base Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.0

    # Neutral daylight Nishita sky
    world = bpy.data.worlds.new("Review_Daylight_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.65
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(225.0)
    sky.air_density = 1.0
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Temporary neutral ground plane for exterior probes (removed/hidden for interior probes if needed, stays at Z=-0.01)
    bpy.ops.mesh.primitive_plane_add(size=180.0, location=(880.0, -267.0, -0.01))
    gnd = bpy.context.active_object
    gnd.name = "__Review_Ground"
    gm = bpy.data.materials.new("__Review_Ground_Mat")
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.20, 0.27, 0.16, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gnd.data.materials.append(gm)
    return world, gnd

def render_probe(scene, cam_obj, name, loc_uvz, target_uvz, lens=28.0, sun_rot_deg=None, world=None):
    if sun_rot_deg is not None and world is not None:
        sky = next((n for n in world.node_tree.nodes if n.type == "TEX_SKY"), None)
        if sky:
            sky.sun_rotation = math.radians(sun_rot_deg)
    loc = uvz_to_world(*loc_uvz)
    tgt = uvz_to_world(*target_uvz)
    cam_obj.location = loc
    direction = (tgt - loc).normalized()
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 500.0
    out_path = os.path.join(RENDERS_DIR, f"{name}.png")
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered {name}.png")
    return out_path

def main():
    print("=== STARTING INDEPENDENT SECOND-PASS REVIEW AUDIT ===")
    actual_sha = sha256_file(ASSET_PATH)
    with open(METADATA_PATH) as f:
        meta = json.load(f)
    with open(MANIFEST_PATH) as f:
        manifest = json.load(f)
    manifest_entry = next((a for a in manifest.get("assets", []) if a.get("id") == "massing_sigma_chi_fid828"), None)

    baseline_info = inspect_baseline()

    # Open target asset fresh (never save!)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    scene = bpy.context.scene

    # Contract & hygiene checks
    scenes = [s.name for s in bpy.data.scenes]
    collections = [c.name for c in bpy.data.collections]
    root = bpy.data.objects.get("AssetRoot_massing_sigma_chi_fid828")
    root_ok = (
        root is not None
        and root.type == "EMPTY"
        and root.parent is None
        and all(abs(x) < 1e-6 for x in root.location)
        and all(abs(x) < 1e-6 for x in root.rotation_euler)
        and all(abs(x - 1.0) < 1e-6 for x in root.scale)
    )

    sole_col = bpy.data.collections.get("Asset_massing_sigma_chi_fid828")
    col_objs = set(sole_col.objects) if sole_col else set()
    unparented = [o.name for o in bpy.data.objects if o != root and o.parent != root]
    stray_objs = [o.name for o in bpy.data.objects if o not in col_objs]
    cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    font_objs = [o.name for o in bpy.data.objects if o.type == "FONT"]
    fonts = [f.name for f in bpy.data.fonts]
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None]
    packed_imgs = [(im.name, list(im.size)) for im in bpy.data.images if im.packed_file is not None]
    ext_libs = [l.filepath for l in bpy.data.libraries]

    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    bad_lights = []
    for l in lights:
        if l.data.type not in ("AREA", "POINT"):
            bad_lights.append((l.name, f"type={l.data.type}"))
        if l.visible_camera or l.visible_glossy or l.visible_transmission:
            bad_lights.append((l.name, f"vis=({l.visible_camera},{l.visible_glossy},{l.visible_transmission})"))

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    total_verts = 0
    total_faces = 0
    for o in mesh_objs:
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            for k in range(3):
                mn[k] = min(mn[k], w[k])
                mx[k] = max(mx[k], w[k])

    # Footprint accuracy check on Ext_Shell base vertices (Z < 0.1)
    shell = bpy.data.objects["Ext_Shell"]
    mw = shell.matrix_world
    shell_base_devs = []
    for v in shell.data.vertices:
        w = mw @ v.co
        if w.z < 0.05:
            sd = abs(signed_dist_poly_2d(w.x, w.y, FOOTPRINT_CCW))
            shell_base_devs.append(sd)
    max_footprint_dev = max(shell_base_devs) if shell_base_devs else None

    print("Running independent triangulated SAT coplanar audit (4mm & 6mm, all 3 categories)...")
    tri_count, sat_results = run_sat_coplanar_audit(mesh_objs, eps_list=(0.004, 0.006))
    print("SAT results:", json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "samples"} for k, v in sat_results.items()}, indent=2))

    print("Running independent interior protrusion check...")
    protrusions = check_interior_protrusions()
    print("Protrusions:", json.dumps({k: v for k, v in protrusions.items() if "samples" not in k}, indent=2))

    print("Running independent 3x3 blocked glazing check...")
    glazing = check_glazing_blockage(mesh_objs)
    print("Glazing:", json.dumps({k: v for k, v in glazing.items() if k not in ("blocked_inward", "blocked_outward")}, indent=2))

    print("Running 3F ceiling & light placement check...")
    ceil_lights = check_3f_ceiling_and_lights()
    print("3F ceiling & lights:", json.dumps(ceil_lights, indent=2))

    print("Running interior exposed brick/slate check...")
    exposed = check_interior_exposed_brick_or_slate()
    print("Exposed exterior materials indoors:", exposed["exposed_exterior_material_hits"])

    mat_audit = check_materials()

    # Save technical inspection report BEFORE rendering so we have it even if anything interrupts
    report = {
        "sha256_actual": actual_sha,
        "sha256_expected": EXPECTED_SHA256,
        "sha256_metadata": meta.get("asset_sha256"),
        "sha256_match": (actual_sha == EXPECTED_SHA256 == meta.get("asset_sha256")),
        "contract": {
            "scenes": scenes,
            "scene_ok": scenes == ["Building_massing_sigma_chi_fid828"],
            "collections": collections,
            "collection_ok": collections == ["Asset_massing_sigma_chi_fid828"],
            "root_ok": root_ok,
            "unparented_objects": unparented,
            "stray_objects": stray_objs,
            "cameras": cameras,
            "font_objects": font_objs,
            "fonts": fonts,
            "packed_images": packed_imgs,
            "unpacked_images": unpacked_imgs,
            "external_libs": ext_libs,
            "light_count": len(lights),
            "bad_lights": bad_lights,
            "mesh_count": len(mesh_objs),
            "total_verts": total_verts,
            "total_faces": total_faces,
            "total_triangles": tri_count,
            "material_count": len(bpy.data.materials),
        },
        "bounds_comparison": {
            "asset_min": [round(x, 4) for x in mn],
            "asset_max": [round(x, 4) for x in mx],
            "asset_size_m": [round(mx[k] - mn[k], 4) for k in range(3)],
            "baseline": baseline_info,
            "manifest_bounds_world_m": manifest_entry.get("bounds_world_m") if manifest_entry else None,
            "manifest_source_bounds_world_m": manifest_entry.get("source_bounds_world_m") if manifest_entry else None,
            "ext_shell_base_max_dev_from_gis_m": round(max_footprint_dev, 5) if max_footprint_dev is not None else None,
        },
        "sat_coplanar_audit": sat_results,
        "interior_protrusions": protrusions,
        "glazing_audit": glazing,
        "ceiling_and_lights_audit": ceil_lights,
        "exposed_exterior_indoors": exposed,
        "materials_summary": mat_audit,
        "probe_renders": [],
    }
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"Wrote initial report to {REPORT_PATH}")

    # Now render 22 fresh independent Cycles METAL GPU probe views
    world, gnd = setup_cycles_metal_and_world(scene)
    cam_data = bpy.data.cameras.new("__Review_Cam")
    cam_obj = bpy.data.objects.new("__Review_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    probes = [
        # --- EXTERIOR PROBES (5) ---
        ("probe_01_ext_portal_signage_close", (-7.5, 11.2, 2.3), (0.2, 14.9, 2.7), 38.0, 215.0),
        ("probe_02_ext_front_gables_valleys", (-14.0, 8.5, 10.5), (1.0, 15.0, 10.8), 38.0, 225.0),
        ("probe_03_ext_rear_dormers_gutter", (24.5, 5.5, 9.8), (13.8, 12.0, 9.6), 42.0, 130.0),
        ("probe_04_ext_rear_patio_service_door", (32.0, 11.0, 3.2), (20.0, 21.0, 2.2), 32.0, 140.0),
        ("probe_05_ext_roof_overview_ne", (38.0, 42.0, 25.0), (12.0, 18.0, 10.0), 35.0, 200.0),

        # --- FLOOR 1 INTERIOR PROBES (7) ---
        ("probe_06_int_1f_foyer_doors_stair", (8.2, 13.0, 1.85), (1.2, 15.2, 1.75), 24.0, 220.0),
        ("probe_07_int_1f_greathall_hearth_close", (7.0, 3.2, 1.65), (7.0, 11.2, 1.65), 28.0, 220.0),
        ("probe_08_int_1f_library_reading", (2.0, 19.6, 1.75), (6.5, 27.5, 1.60), 24.0, 220.0),
        ("probe_09_int_1f_dining_and_kitchen_pass", (13.5, 24.2, 1.75), (21.5, 28.2, 1.65), 26.0, 220.0),
        ("probe_10_int_1f_kitchen_full", (26.2, 24.5, 1.85), (21.2, 29.0, 1.55), 22.0, 220.0),
        ("probe_11_int_1f_powder_room", (10.5, 21.8, 1.65), (12.6, 23.6, 1.35), 22.0, 220.0),
        ("probe_12_int_1f_rear_stairwell", (10.4, 29.2, 1.70), (12.8, 26.4, 2.20), 22.0, 220.0),

        # --- FLOOR 2 INTERIOR PROBES (6) ---
        ("probe_13_int_2f_stair_gallery_guards", (2.2, 13.5, 5.55), (10.5, 16.0, 5.15), 24.0, 220.0),
        ("probe_14_int_2f_chapter_meeting_hall", (1.6, 2.2, 5.55), (6.8, 9.6, 5.30), 24.0, 220.0),
        ("probe_15_int_2f_corridor_doors", (7.2, 17.5, 5.50), (7.2, 28.0, 5.35), 24.0, 220.0),
        ("probe_16_int_2f_laundry_room", (14.6, 29.2, 5.55), (19.6, 29.5, 5.05), 22.0, 220.0),
        ("probe_17_int_2f_bath_showers_vanity", (19.5, 25.5, 5.50), (15.0, 24.2, 5.20), 22.0, 220.0),
        ("probe_18_int_2f_bedroom_205_double", (21.0, 25.0, 5.55), (26.2, 29.5, 5.15), 24.0, 220.0),

        # --- FLOOR 3 INTERIOR PROBES (4) ---
        ("probe_19_int_3f_gable_lounge_arched", (7.6, 14.8, 8.70), (1.0, 14.9, 8.95), 24.0, 220.0),
        ("probe_20_int_3f_stair_landing_guards", (4.0, 15.5, 8.85), (10.5, 15.8, 8.20), 24.0, 220.0),
        ("probe_21_int_3f_bedroom_sloped_window", (5.5, 22.8, 8.70), (1.2, 19.6, 8.85), 24.0, 220.0),
        ("probe_22_int_3f_communal_bath", (15.0, 24.5, 8.65), (19.5, 25.2, 8.45), 22.0, 220.0),
    ]

    rendered_paths = []
    for name, loc, tgt, lens, srot in probes:
        p = render_probe(scene, cam_obj, name, loc, tgt, lens=lens, sun_rot_deg=srot, world=world)
        rendered_paths.append(p)

    report["probe_renders"] = rendered_paths
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print("=== INDEPENDENT REVIEW INSPECTION & 22 PROBE RENDERS COMPLETE ===")

if __name__ == "__main__":
    main()
