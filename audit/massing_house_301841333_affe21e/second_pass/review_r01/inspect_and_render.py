"""Independent Blender 5.3.1 audit + Cycles verification probe renderer for R194 Delta Delta Delta review_r01.
Strictly read-only with respect to the .blend asset; writes ONLY under review_r01/.
"""
import hashlib
import json
import math
import os
import sys
import time
from collections import defaultdict, deque

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

REPO_ROOT = "/Users/tobin/Documents/Code/Blender/PurdueMap"
BUILDING_ID = "massing_house_301841333_affe21e"
ASSET_PATH = os.path.join(REPO_ROOT, "modular", "buildings", f"{BUILDING_ID}.blend")
REVIEW_DIR = os.path.join(REPO_ROOT, "audit", BUILDING_ID, "second_pass", "review_r01")
RENDERS_DIR = os.path.join(REVIEW_DIR, "renders")
REPORT_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
os.makedirs(RENDERS_DIR, exist_ok=True)

THETA = math.radians(-4.98)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def uv_to_xy(u, v):
    return (u * COS_T - v * SIN_T, u * SIN_T + v * COS_T)


def xy_to_uv(x, y):
    return (x * COS_T + y * SIN_T, -x * SIN_T + y * COS_T)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tri_2d_overlap_area(a2, b2):
    """Exact 2D Sutherland-Hodgman polygon intersection area of two triangles."""
    def clip(poly, p1, p2):
        out = []
        if not poly:
            return out
        ex, ey = p2[0] - p1[0], p2[1] - p1[1]

        def inside(pt):
            return ex * (pt[1] - p1[1]) - ey * (pt[0] - p1[0]) >= -1e-9

        def intersect(s, e):
            dx, dy = e[0] - s[0], e[1] - s[1]
            denom = ex * dy - ey * dx
            if abs(denom) < 1e-12:
                return s
            t = ((p1[0] - s[0]) * dy - (p1[1] - s[1]) * dx)
            # Use line-line intersection
            t_se = ((p1[0] - s[0]) * ey - (p1[1] - s[1]) * ex) / (-denom)
            return (s[0] + t_se * dx, s[1] + t_se * dy)

        prev = poly[-1]
        prev_in = inside(prev)
        for cur in poly:
            cur_in = inside(cur)
            if cur_in:
                if not prev_in:
                    out.append(intersect(prev, cur))
                out.append(cur)
            elif prev_in:
                out.append(intersect(prev, cur))
            prev, prev_in = cur, cur_in
        return out

    # Ensure CCW winding for clipper
    def signed_area(pts):
        s = 0.0
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            s += x1 * y2 - x2 * y1
        return 0.5 * s

    pA = list(a2)
    pB = list(b2)
    if signed_area(pA) < 0:
        pA.reverse()
    if signed_area(pB) < 0:
        pB.reverse()

    poly = pA
    for i in range(3):
        poly = clip(poly, pB[i], pB[(i + 1) % 3])
        if len(poly) < 3:
            return 0.0
    return abs(signed_area(poly))


def run_sat_coplanar_audit(mesh_objs, eps_list=(0.004, 0.006)):
    """Strict 3-category BVH SAT coplanar overlap audit at 4mm and 6mm."""
    tris = []  # (v0, v1, v2, normal, d, obj_name, mat_name, tri_idx, u_axis, v_axis)
    verts_all = []
    polys_all = []

    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        me.calc_loop_triangles()
        mats = [m.name if m else "<none>" for m in me.materials]
        world_verts = [mw @ v.co for v in me.vertices]
        for lt in me.loop_triangles:
            v0, v1, v2 = world_verts[lt.vertices[0]], world_verts[lt.vertices[1]], world_verts[lt.vertices[2]]
            e1 = v1 - v0
            e2 = v2 - v0
            cr = e1.cross(e2)
            area2 = cr.length
            if area2 < 1e-8:
                continue
            n = cr / area2
            d = n.dot(v0)
            u_ax = e1.normalized()
            v_ax = n.cross(u_ax)
            mat_name = mats[lt.material_index] if lt.material_index < len(mats) else "<none>"
            base = len(verts_all)
            verts_all.extend((v0, v1, v2))
            polys_all.append((base, base + 1, base + 2))
            tris.append((v0, v1, v2, n, d, obj.name, mat_name, u_ax, v_ax))

    bvh = BVHTree.FromPolygons(verts_all, polys_all, all_triangles=True)
    # Use maximum eps for a single BVH overlap query by building inflated AABBs?
    # BVHTree.overlap with epsilon parameter is available in Blender 5.3!
    max_eps = max(eps_list)
    pairs = bvh.overlap(bvh)
    # Wait: BVHTree.overlap(other) has NO epsilon argument; to catch coplanar tris up to 6mm apart,
    # build an inflated bounding-box grid / spatial hash over triangles!
    del bvh

    # Spatial grid hash with cell size 0.25m for fast exact candidate finding within max_eps
    cell = 0.25
    grid = defaultdict(list)
    aabbs = []
    for idx, t in enumerate(tris):
        v0, v1, v2 = t[0], t[1], t[2]
        mnx = min(v0.x, v1.x, v2.x) - max_eps
        mxx = max(v0.x, v1.x, v2.x) + max_eps
        mny = min(v0.y, v1.y, v2.y) - max_eps
        mxy = max(v0.y, v1.y, v2.y) + max_eps
        mnz = min(v0.z, v1.z, v2.z) - max_eps
        mxz = max(v0.z, v1.z, v2.z) + max_eps
        aabbs.append((mnx, mxx, mny, mxy, mnz, mxz))
        # Large triangles (floors/walls) span many cells; put triangles spanning >200 cells in 'large'
        ix0, ix1 = int(math.floor(mnx / cell)), int(math.floor(mxx / cell))
        iy0, iy1 = int(math.floor(mny / cell)), int(math.floor(mxy / cell))
        iz0, iz1 = int(math.floor(mnz / cell)), int(math.floor(mxz / cell))
        if (ix1 - ix0 + 1) * (iy1 - iy0 + 1) * (iz1 - iz0 + 1) > 120:
            grid[("LARGE",)].append(idx)
        else:
            for ix in range(ix0, ix1 + 1):
                for iy in range(iy0, iy1 + 1):
                    for iz in range(iz0, iz1 + 1):
                        grid[(ix, iy, iz)].append(idx)

    # Better: use Blender's BVHTree on a tiny box-per-tri? Actually let's use exact axis-aligned BVHTree
    # by expanding each tri's vertices slightly? No, spatial hash + large list is super fast if we bucket by plane!
    # Even better: coplanar triangles have |n1.dot(n2)| > 0.999 AND |d1 - d2| <= max_eps!
    # Quantize canonical normal (sign-flipped so first nonzero component > 0) to 0.02 grid!
    plane_buckets = defaultdict(list)
    for idx, t in enumerate(tris):
        n = t[3]
        d = t[4]
        # Canonicalize normal direction
        if n.x < -1e-4 or (abs(n.x) <= 1e-4 and (n.y < -1e-4 or (abs(n.y) <= 1e-4 and n.z < 0))):
            cn = -n
            cd = -d
        else:
            cn = n
            cd = d
        key = (round(cn.x * 20), round(cn.y * 20), round(cn.z * 20))
        plane_buckets[key].append((cd, idx))

    results = {}
    for eps in eps_list:
        results[f"{int(round(eps*1000))}mm"] = {
            "diff_mat_same_normal": 0,
            "cross_obj_same_mat_same_normal": 0,
            "same_obj_same_mat_same_normal": 0,
            "opp_normal_total": 0,
            "samples": [],
        }

    for key, items in plane_buckets.items():
        items.sort(key=lambda x: x[0])
        n_items = len(items)
        for a_pos in range(n_items):
            cd_a, i = items[a_pos]
            tA = tris[i]
            bbA = aabbs[i]
            for b_pos in range(a_pos + 1, n_items):
                cd_b, j = items[b_pos]
                if cd_b - cd_a > max_eps + 1e-4:
                    break
                bbB = aabbs[j]
                if bbA[1] < bbB[0] or bbB[1] < bbA[0] or bbA[3] < bbB[2] or bbB[3] < bbA[2] or bbA[5] < bbB[4] or bbB[5] < bbA[4]:
                    continue
                tB = tris[j]
                dot_n = tA[3].dot(tB[3])
                if abs(dot_n) < 0.998:
                    continue
                # True perpendicular distance between triangle planes
                dist = abs(tA[3].dot(tB[0] - tA[0]))
                if dist > max_eps:
                    continue
                # Project both triangles into tA's 2D plane
                o = tA[0]
                u_ax, v_ax = tA[7], tA[8]
                a2 = [((p - o).dot(u_ax), (p - o).dot(v_ax)) for p in (tA[0], tA[1], tA[2])]
                b2 = [((p - o).dot(u_ax), (p - o).dot(v_ax)) for p in (tB[0], tB[1], tB[2])]
                area = tri_2d_overlap_area(a2, b2)
                if area < 1e-5:  # >= 0.1 cm^2
                    continue
                same_n = dot_n > 0
                for eps in eps_list:
                    if dist <= eps:
                        rec = results[f"{int(round(eps*1000))}mm"]
                        if not same_n:
                            rec["opp_normal_total"] += 1
                        else:
                            if tA[6] != tB[6]:
                                rec["diff_mat_same_normal"] += 1
                                cat = "diff_mat"
                            elif tA[5] != tB[5]:
                                rec["cross_obj_same_mat_same_normal"] += 1
                                cat = "cross_obj_same_mat"
                            else:
                                rec["same_obj_same_mat_same_normal"] += 1
                                cat = "same_obj_same_mat"
                            if len(rec["samples"]) < 15:
                                c = (tA[0] + tA[1] + tA[2]) / 3.0
                                rec["samples"].append({
                                    "cat": cat,
                                    "pair": f"{tA[5]}:{tA[6]} <-> {tB[5]}:{tB[6]}",
                                    "dist_mm": round(dist * 1000, 2),
                                    "area_cm2": round(area * 1e4, 2),
                                    "pos": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                                })

    return {"triangles_evaluated": len(tris), "results": results}


def run_closed_shells_audit(mesh_objs):
    """Centroid-referenced signed volume per connected closed manifold component."""
    total_closed = 0
    inverted = []
    for obj in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        visited = set()
        for f in bm.faces:
            if f.index in visited:
                continue
            comp = []
            q = deque([f])
            visited.add(f.index)
            while q:
                cur = q.popleft()
                comp.append(cur)
                for e in cur.edges:
                    for lf in e.link_faces:
                        if lf.index not in visited:
                            visited.add(lf.index)
                            q.append(lf)
            # Check if closed (all edges in component have exactly 2 link faces in component)
            edges_seen = set()
            is_closed = True
            for cf in comp:
                for e in cf.edges:
                    if e.index not in edges_seen:
                        edges_seen.add(e.index)
                        if len(e.link_faces) != 2:
                            is_closed = False
                            break
                if not is_closed:
                    break
            if not is_closed or len(comp) < 4:
                continue
            total_closed += 1
            # Centroid-referenced signed volume
            pts = [v.co for cf in comp for v in cf.verts]
            centroid = sum(pts, Vector((0, 0, 0))) / len(pts)
            vol = 0.0
            for cf in comp:
                v0 = cf.verts[0].co - centroid
                for k in range(1, len(cf.verts) - 1):
                    v1 = cf.verts[k].co - centroid
                    v2 = cf.verts[k + 1].co - centroid
                    vol += v0.dot(v1.cross(v2)) / 6.0
            if vol < -1e-7:
                inverted.append({
                    "object": obj.name,
                    "faces": len(comp),
                    "signed_vol": round(vol, 6),
                    "centroid": [round(centroid.x, 3), round(centroid.y, 3), round(centroid.z, 3)],
                })
        bm.free()
    return {"total_closed_shells": total_closed, "inverted_count": len(inverted), "inverted_samples": inverted[:20]}


def run_floating_audit(mesh_objs, tol_mm=18.0):
    """Strict symmetric surface-to-surface connected-component grounding audit at tol_mm."""
    tol = tol_mm / 1000.0
    furn = bpy.data.objects.get("DDD_InteriorFurnishings")
    if not furn:
        return {"error": "DDD_InteriorFurnishings not found"}

    # Build BVH of ALL non-furnishing meshes
    support_verts, support_polys = [], []
    for obj in mesh_objs:
        if obj.name == "DDD_InteriorFurnishings":
            continue
        mw = obj.matrix_world
        me = obj.data
        me.calc_loop_triangles()
        wv = [mw @ v.co for v in me.vertices]
        for lt in me.loop_triangles:
            b = len(support_verts)
            support_verts.extend((wv[lt.vertices[0]], wv[lt.vertices[1]], wv[lt.vertices[2]]))
            support_polys.append((b, b + 1, b + 2))
    support_bvh = BVHTree.FromPolygons(support_verts, support_polys, all_triangles=True)

    bm = bmesh.new()
    bm.from_mesh(furn.data)
    bm.transform(furn.matrix_world)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    mats = [m.name if m else "<none>" for m in furn.data.materials]

    visited = set()
    islands = []
    for f in bm.faces:
        if f.index in visited:
            continue
        comp = []
        q = deque([f])
        visited.add(f.index)
        while q:
            cur = q.popleft()
            comp.append(cur)
            for e in cur.edges:
                for lf in e.link_faces:
                    if lf.index not in visited:
                        visited.add(lf.index)
                        q.append(lf)
        vset = {v.index: v.co.copy() for cf in comp for v in cf.verts}
        pts = list(vset.values())
        tris_i = []
        iverts, ipolys = [], []
        for cf in comp:
            vs = [v.co.copy() for v in cf.verts]
            for k in range(1, len(vs) - 1):
                tris_i.append((vs[0], vs[k], vs[k + 1]))
                b = len(iverts)
                iverts.extend((vs[0], vs[k], vs[k + 1]))
                ipolys.append((b, b + 1, b + 2))
        mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        mat_counts = defaultdict(int)
        for cf in comp:
            mname = mats[cf.material_index] if cf.material_index < len(mats) else "<none>"
            mat_counts[mname] += 1
        top_mat = max(mat_counts.items(), key=lambda kv: kv[1])[0]
        islands.append({
            "idx": len(islands),
            "pts": pts,
            "tris": tris_i,
            "bvh": BVHTree.FromPolygons(iverts, ipolys, all_triangles=True) if ipolys else None,
            "mn": mn,
            "mx": mx,
            "mat": top_mat,
            "faces": len(comp),
        })
    bm.free()

    def aabb_close(a, b, t):
        return not (
            a["mx"].x + t < b["mn"].x or b["mx"].x + t < a["mn"].x or
            a["mx"].y + t < b["mn"].y or b["mx"].y + t < a["mn"].y or
            a["mx"].z + t < b["mn"].z or b["mx"].z + t < a["mn"].z
        )

    def islands_touch(a, b, t):
        if not aabb_close(a, b, t):
            return False
        # Exact intersection check first
        if a["bvh"] and b["bvh"] and a["bvh"].overlap(b["bvh"]):
            return True
        # Symmetric vertex-to-surface proximity
        if b["bvh"]:
            for p in a["pts"]:
                loc, _, _, dist = b["bvh"].find_nearest(p, t)
                if loc is not None and dist <= t:
                    return True
        if a["bvh"]:
            for p in b["pts"]:
                loc, _, _, dist = a["bvh"].find_nearest(p, t)
                if loc is not None and dist <= t:
                    return True
        return False

    # Step 1: Islands touching building structure (exact overlap OR vertex-to-structure within tol)
    grounded = set()
    for isl in islands:
        hit = False
        if isl["bvh"] and isl["bvh"].overlap(support_bvh):
            hit = True
        else:
            for p in isl["pts"]:
                loc, _, _, dist = support_bvh.find_nearest(p, tol)
                if loc is not None and dist <= tol:
                    hit = True
                    break
        if hit:
            grounded.add(isl["idx"])

    # Step 2: Build spatial grid over islands for fast symmetric BFS propagation
    cell = 0.5
    grid = defaultdict(list)
    for isl in islands:
        ix0, ix1 = int(math.floor((isl["mn"].x - tol) / cell)), int(math.floor((isl["mx"].x + tol) / cell))
        iy0, iy1 = int(math.floor((isl["mn"].y - tol) / cell)), int(math.floor((isl["mx"].y + tol) / cell))
        iz0, iz1 = int(math.floor((isl["mn"].z - tol) / cell)), int(math.floor((isl["mx"].z + tol) / cell))
        for ix in range(ix0, ix1 + 1):
            for iy in range(iy0, iy1 + 1):
                for iz in range(iz0, iz1 + 1):
                    grid[(ix, iy, iz)].append(isl["idx"])

    q = deque(grounded)
    while q:
        gi = q.popleft()
        g_isl = islands[gi]
        ix0, ix1 = int(math.floor((g_isl["mn"].x - tol) / cell)), int(math.floor((g_isl["mx"].x + tol) / cell))
        iy0, iy1 = int(math.floor((g_isl["mn"].y - tol) / cell)), int(math.floor((g_isl["mx"].y + tol) / cell))
        iz0, iz1 = int(math.floor((g_isl["mn"].z - tol) / cell)), int(math.floor((g_isl["mx"].z + tol) / cell))
        cands = set()
        for ix in range(ix0, ix1 + 1):
            for iy in range(iy0, iy1 + 1):
                for iz in range(iz0, iz1 + 1):
                    for ci in grid[(ix, iy, iz)]:
                        if ci not in grounded:
                            cands.add(ci)
        for ci in cands:
            if islands_touch(g_isl, islands[ci], tol):
                grounded.add(ci)
                q.append(ci)

    floating = []
    if len(grounded) < len(islands):
        g_verts, g_polys = list(support_verts), list(support_polys)
        for gi in grounded:
            for a, b, c in islands[gi]["tris"]:
                base = len(g_verts)
                g_verts.extend((a, b, c))
                g_polys.append((base, base + 1, base + 2))
        all_bvh = BVHTree.FromPolygons(g_verts, g_polys, all_triangles=True)
        for isl in islands:
            if isl["idx"] not in grounded:
                min_d = 999.0
                for p in isl["pts"]:
                    loc, _, _, dist = all_bvh.find_nearest(p)
                    if loc is not None and dist < min_d:
                        min_d = dist
                u, v = xy_to_uv((isl["mn"].x + isl["mx"].x) * 0.5, (isl["mn"].y + isl["mx"].y) * 0.5)
                floating.append({
                    "mat": isl["mat"],
                    "faces": isl["faces"],
                    "min_gap_mm": round(min_d * 1000.0, 1),
                    "uv_center": [round(u, 2), round(v, 2)],
                    "z_range": [round(isl["mn"].z, 3), round(isl["mx"].z, 3)],
                    "size_m": [round(isl["mx"].x - isl["mn"].x, 3), round(isl["mx"].y - isl["mn"].y, 3), round(isl["mx"].z - isl["mn"].z, 3)],
                })
        floating.sort(key=lambda x: -x["min_gap_mm"])

    return {
        "tol_mm": tol_mm,
        "total_islands": len(islands),
        "grounded_count": len(grounded),
        "floating_count": len(floating),
        "floating_samples": floating[:30],
    }


def run_glazing_blockage_audit(mesh_objs):
    """Check if every glass pane in DDD_Glazing is unobstructed from exterior."""
    glz = bpy.data.objects.get("DDD_Glazing")
    if not glz:
        return {"error": "DDD_Glazing not found"}

    # Build BVH of opaque exterior/interior structural meshes (excluding glazing)
    obs_v, obs_p = [], []
    obs_meta = []
    for obj in mesh_objs:
        if obj.name == "DDD_Glazing":
            continue
        mw = obj.matrix_world
        me = obj.data
        me.calc_loop_triangles()
        mats = [m.name if m else "<none>" for m in me.materials]
        wv = [mw @ v.co for v in me.vertices]
        for lt in me.loop_triangles:
            b = len(obs_v)
            obs_v.extend((wv[lt.vertices[0]], wv[lt.vertices[1]], wv[lt.vertices[2]]))
            obs_p.append((b, b + 1, b + 2))
            obs_meta.append(f"{obj.name}:{mats[lt.material_index] if lt.material_index < len(mats) else '<none>'}")
    obs_bvh = BVHTree.FromPolygons(obs_v, obs_p, all_triangles=True)

    mw = glz.matrix_world
    me = glz.data
    blocked = []
    total = 0
    for poly in me.polygons:
        if poly.area < 0.05:  # skip thin glass-thickness rim edges
            continue
        total += 1
        pts = [mw @ me.vertices[vi].co for vi in poly.vertices]
        center = sum(pts, Vector((0, 0, 0))) / len(pts)
        n = (mw.to_3x3() @ poly.normal).normalized()
        # Check short probe in both normal directions (4cm..22cm) to catch backing walls blocking the window
        hit_pos = obs_bvh.ray_cast(center + n * 0.03, n, 0.25)
        hit_neg = obs_bvh.ray_cast(center - n * 0.03, -n, 0.25)
        if hit_pos[0] is not None and hit_neg[0] is not None:
            u, v = xy_to_uv(center.x, center.y)
            blocked.append({
                "poly": poly.index,
                "uv": [round(u, 2), round(v, 2)],
                "z": round(center.z, 2),
                "blocker": f"{obs_meta[hit_pos[2]]} / {obs_meta[hit_neg[2]]}",
            })
    return {"total_glazing_polys": total, "blocked_count": len(blocked), "blocked_samples": blocked[:20]}


def run_uv_mirror_audit(mesh_objs):
    """Check for mirrored UVs on image-textured materials (Crest, Composite, Landscape, WovenRug)."""
    img_mats = set()
    for m in bpy.data.materials:
        if m.use_nodes and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image:
                    img_mats.add(m.name)
    neg_uv_faces = []
    total_img_faces = 0
    for obj in mesh_objs:
        me = obj.data
        if not me.uv_layers:
            continue
        uv_layer = me.uv_layers.active.data
        mats = [m.name if m else "<none>" for m in me.materials]
        mw = obj.matrix_world
        for poly in me.polygons:
            mname = mats[poly.material_index] if poly.material_index < len(mats) else "<none>"
            if mname not in img_mats:
                continue
            if poly.area < 0.08:  # skip thin rug/canvas rim edges
                continue
            n_w = (mw.to_3x3() @ poly.normal).normalized()
            if mname == "DDD_RugWoven" and n_w.z < 0.5:  # skip rug underside
                continue
            total_img_faces += 1
            uvs = [uv_layer[li].uv for li in poly.loop_indices]
            area = 0.0
            for i in range(len(uvs)):
                u1, v1 = uvs[i]
                u2, v2 = uvs[(i + 1) % len(uvs)]
                area += u1 * v2 - u2 * v1
            if area < -1e-6:
                c = mw @ poly.center
                neg_uv_faces.append({
                    "object": obj.name,
                    "mat": mname,
                    "uv_signed_area": round(0.5 * area, 5),
                    "pos": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                })
    return {
        "image_materials": sorted(img_mats),
        "total_image_textured_faces": total_img_faces,
        "mirrored_uv_face_count": len(neg_uv_faces),
        "samples": neg_uv_faces[:15],
    }


def run_roof_and_dimension_analysis(mesh_objs):
    """Measure exact ridge Z heights (main vs end gables), eave Z, floor Zs, and window counts per elevation."""
    roof = bpy.data.objects.get("DDD_Roofs")
    roof_info = {}
    if roof:
        mw = roof.matrix_world
        pts_uvz = []
        for v in roof.data.vertices:
            w = mw @ v.co
            u, v_c = xy_to_uv(w.x, w.y)
            pts_uvz.append((u, v_c, w.z))
        # Separate roof shingle vertices from vents (by material)
        mats = [m.name if m else "<none>" for m in roof.data.materials]
        shingle_z = defaultdict(list)
        for poly in roof.data.polygons:
            mname = mats[poly.material_index] if poly.material_index < len(mats) else "<none>"
            if "Shingle" in mname or "Roof" in mname:
                for vi in poly.vertices:
                    w = mw @ roof.data.vertices[vi].co
                    u, vc = xy_to_uv(w.x, w.y)
                    if -9.0 < u < 9.0:
                        shingle_z["central_spine"].append(w.z)
                    elif u < -22.5:
                        shingle_z["west_end_bay"].append(w.z)
                    elif u > 22.5:
                        shingle_z["east_end_bay"].append(w.z)
                    elif -22.5 <= u <= -9.5:
                        shingle_z["west_cross_wing"].append(w.z)
                    elif 9.5 <= u <= 22.5:
                        shingle_z["east_cross_wing"].append(w.z)
        for k, zs in shingle_z.items():
            roof_info[k] = {"min_z": round(min(zs), 3), "max_z": round(max(zs), 3)}
    return roof_info


def setup_probe_scene(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.refresh_devices()
    used_gpu = False
    for backend in ("METAL", "CUDA", "OPTIX"):
        try:
            prefs.compute_device_type = backend
            prefs.refresh_devices()
            devs = [d for d in prefs.devices if d.type != "CPU"]
            if devs:
                for d in prefs.devices:
                    d.use = True
                scene.cycles.device = "GPU"
                used_gpu = True
                break
        except Exception:
            pass
    if not used_gpu:
        scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    scene.cycles.samples = 48
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Base Contrast"
    scene.view_settings.exposure = 0.0

    # Neutral Nishita daylight sky
    world = bpy.data.worlds.new("ProbeWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(42)
    sky.sun_rotation = math.radians(-145)
    bg.inputs["Strength"].default_value = 0.65
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Ground lawn plane at Z = -0.02 so building plinth sits cleanly
    bpy.ops.mesh.primitive_plane_add(size=180, location=(0, 0, -0.02))
    gnd = bpy.context.active_object
    gnd.name = "_ProbeGround"
    gmat = bpy.data.materials.new("_ProbeLawn")
    gmat.use_nodes = True
    bsdf = gmat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.21, 0.09, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gnd.data.materials.append(gmat)

    cam_data = bpy.data.cameras.new("_ProbeCam")
    cam = bpy.data.objects.new("_ProbeCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam, used_gpu


def aim_camera(cam, eye_uvz, target_uvz, lens=32.0):
    ex, ey = uv_to_xy(eye_uvz[0], eye_uvz[1])
    tx, ty = uv_to_xy(target_uvz[0], target_uvz[1])
    eye = Vector((ex, ey, eye_uvz[2]))
    tgt = Vector((tx, ty, target_uvz[2]))
    cam.location = eye
    cam.data.lens = lens
    cam.data.clip_start = 0.05
    cam.data.clip_end = 400.0
    direction = (tgt - eye).normalized()
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def main():
    t0 = time.time()
    asset_sha = sha256_file(ASSET_PATH)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    scene = bpy.context.scene

    # 1. Contract & datablock verification
    exp_scene = f"Building_{BUILDING_ID}"
    exp_col = f"Asset_{BUILDING_ID}"
    exp_root = f"AssetRoot_{BUILDING_ID}"

    top_cols = list(scene.collection.children)
    sole_col_ok = len(top_cols) == 1 and top_cols[0].name == exp_col
    col = bpy.data.collections.get(exp_col)
    root = bpy.data.objects.get(exp_root)
    root_ok = (
        root is not None
        and root.type == "EMPTY"
        and root.location.length < 1e-6
        and Vector(root.rotation_euler).length < 1e-6
        and (root.scale - Vector((1, 1, 1))).length < 1e-6
    )

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    light_objs = [o for o in bpy.data.objects if o.type == "LIGHT"]
    cam_objs = [o for o in bpy.data.objects if o.type == "CAMERA"]
    font_objs = [o for o in bpy.data.objects if o.type == "FONT"]
    stray = [o.name for o in bpy.data.objects if col and o.name not in col.objects]
    unparented = [o.name for o in bpy.data.objects if o.name != exp_root and o.parent != root]
    visible_lights = [
        o.name for o in light_objs
        if o.visible_camera or o.visible_glossy or o.visible_transmission
    ]
    visible_camera_lights = [o.name for o in light_objs if o.visible_camera]

    # Bounds
    xs, ys, zs = [], [], []
    total_verts = 0
    total_polys = 0
    for o in mesh_objs:
        total_verts += len(o.data.vertices)
        total_polys += len(o.data.polygons)
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            xs.append(w.x)
            ys.append(w.y)
            zs.append(w.z)
    bounds_local = {
        "x": [round(min(xs), 4), round(max(xs), 4)],
        "y": [round(min(ys), 4), round(max(ys), 4)],
        "z": [round(min(zs), 4), round(max(zs), 4)],
        "size": [round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4), round(max(zs) - min(zs), 4)],
    }

    # Images & libraries
    unpacked_imgs = []
    packed_imgs = []
    for img in bpy.data.images:
        if img.source == "GENERATED" or img.name in ("Render Result", "Viewer Node"):
            continue
        if img.packed_file is None:
            unpacked_imgs.append({"name": img.name, "filepath": img.filepath})
        else:
            packed_imgs.append({"name": img.name, "size": list(img.size), "filepath": img.filepath})

    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    # Flat 2-node shaders
    flat_shaders = []
    bump_count = 0
    for m in bpy.data.materials:
        if m.name == "Dots Stroke":
            continue
        if not m.use_nodes or not m.node_tree:
            flat_shaders.append(m.name)
            continue
        nodes = list(m.node_tree.nodes)
        has_bump = any(n.type in ("BUMP", "NORMAL_MAP", "DISPLACEMENT") for n in nodes)
        if has_bump:
            bump_count += 1
        if len(nodes) <= 2:
            flat_shaders.append(m.name)

    # Heavy geometric audits
    sat_res = run_sat_coplanar_audit(mesh_objs, eps_list=(0.004, 0.006))
    shells_res = run_closed_shells_audit(mesh_objs)
    float_18 = run_floating_audit(mesh_objs, tol_mm=18.0)
    float_25 = run_floating_audit(mesh_objs, tol_mm=25.0)
    glazing_res = run_glazing_blockage_audit(mesh_objs)
    uv_res = run_uv_mirror_audit(mesh_objs)
    roof_dims = run_roof_and_dimension_analysis(mesh_objs)

    # Massing keyword check (informational for r01 before finalization)
    report = {
        "building_id": BUILDING_ID,
        "asset_path": ASSET_PATH,
        "asset_sha256": asset_sha,
        "file_size_bytes": os.path.getsize(ASSET_PATH),
        "blender_version": bpy.app.version_string,
        "contract": {
            "scene_name": scene.name,
            "scene_ok": scene.name == exp_scene,
            "sole_collection_ok": sole_col_ok,
            "root_ok": root_ok,
            "object_count": len(bpy.data.objects),
            "mesh_count": len(mesh_objs),
            "light_count": len(light_objs),
            "total_verts": total_verts,
            "total_polys": total_polys,
            "stray_objects": stray,
            "unparented_objects": unparented,
            "camera_objects": [o.name for o in cam_objs],
            "font_objects": [o.name for o in font_objs],
            "font_datablocks": [f.name for f in bpy.data.fonts if f.name != "Bfont Regular"],
            "external_libraries": ext_libs,
            "visible_camera_lights": visible_camera_lights,
            "visible_any_ray_lights": visible_lights,
            "packed_images": packed_imgs,
            "unpacked_images": unpacked_imgs,
        },
        "bounds_local_m": bounds_local,
        "roof_section_z_m": roof_dims,
        "materials": {
            "total_materials": len([m for m in bpy.data.materials if m.name != "Dots Stroke"]),
            "flat_2node_count": len(flat_shaders),
            "flat_2node_names": flat_shaders,
            "bump_material_count": bump_count,
        },
        "sat_coplanar_audit": sat_res,
        "closed_shells_audit": shells_res,
        "floating_18mm_audit": float_18,
        "floating_25mm_audit": float_25,
        "glazing_blockage_audit": glazing_res,
        "uv_mirror_audit": uv_res,
    }

    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"[AUDIT DONE in {time.time()-t0:.1f}s] Report -> {REPORT_PATH}")
    print(json.dumps({
        "sha256": asset_sha,
        "sat_4mm": {k: v for k, v in sat_res["results"]["4mm"].items() if k != "samples"},
        "sat_6mm": {k: v for k, v in sat_res["results"]["6mm"].items() if k != "samples"},
        "inverted_shells": shells_res["inverted_count"],
        "floating_18mm": float_18["floating_count"],
        "floating_25mm": float_25["floating_count"],
        "blocked_glazing": glazing_res["blocked_count"],
        "mirrored_uvs": uv_res["mirrored_uv_face_count"],
        "flat_shaders": len(flat_shaders),
        "roof_z": roof_dims,
    }, indent=2))

    # 2. Independent Cycles Verification Probe Renders
    cam, used_gpu = setup_probe_scene(scene)
    probes = [
        # Matched Bird's Eye 45-deg obliques & closeups
        ("probe_ext_01_south_birdseye_match.png", (0.0, -48.0, 38.0), (0.0, 0.0, 4.5), 42.0, 0.0),
        ("probe_ext_02_east_birdseye_match.png", (52.0, 0.0, 36.0), (8.0, 0.0, 4.5), 44.0, 0.0),
        ("probe_ext_03_west_birdseye_match.png", (-52.0, 0.0, 36.0), (-8.0, 0.0, 4.5), 44.0, 0.0),
        ("probe_ext_04_courtyard_corner_match.png", (-5.2, -11.4, 1.65), (-9.6, -7.2, 2.1), 28.0, 0.0),
        ("probe_ext_05_portico_steps_closeup.png", (-8.5, -23.5, 2.2), (0.3, -12.5, 1.5), 35.0, 0.0),
        ("probe_ext_06_east_egress_closeup.png", (38.0, -5.0, 4.2), (27.5, 0.5, 3.0), 38.0, 0.0),
        # Interior probes covering unshown rooms + closeups of key transitions
        ("probe_int_01_foyer_stair_base.png", (-3.8, -5.2, 1.55), (0.8, 3.5, 1.7), 26.0, 0.5),
        ("probe_int_02_1f_central_west_gallery.png", (-7.2, -5.5, 1.6), (-7.2, 5.0, 1.4), 24.0, 0.5),
        ("probe_int_03_1f_director_suite.png", (27.2, -3.5, 1.6), (23.2, -0.5, 1.2), 24.0, 0.6),
        ("probe_int_04_1f_kitchen_sink_fridges.png", (-19.5, 5.2, 1.65), (-12.0, 12.2, 1.3), 24.0, 0.4),
        ("probe_int_05_2f_stair_arrival.png", (5.5, 5.8, 5.65), (-1.5, 1.5, 4.9), 26.0, 0.5),
        ("probe_int_06_2f_spa_bath_closeup.png", (-13.5, 12.2, 5.6), (-19.5, 5.5, 5.1), 24.0, 0.5),
        ("probe_int_07_2f_east_stair_and_suite.png", (27.2, 3.5, 5.65), (23.2, -2.0, 5.0), 24.0, 0.6),
        ("probe_int_08_2f_bedroom201_reverse.png", (-16.2, -12.0, 5.55), (-11.2, -8.5, 5.2), 24.0, 0.5),
    ]

    for fname, eye, tgt, lens, exp in probes:
        aim_camera(cam, eye, tgt, lens=lens)
        scene.view_settings.exposure = exp
        scene.render.filepath = os.path.join(RENDERS_DIR, fname)
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {fname} (GPU={used_gpu})")


if __name__ == "__main__":
    main()
