"""
R196 Faith West Community Center (massing_faith_west_community_center_84aa829)
Fresh-open Blender 5.3.1 comprehensive technical audit + Cycles Metal GPU render suite.

Modes:
  AUDIT_ONLY=1   -> Run all technical gates and write audit_report.json (fast, ~20s)
  RENDER_EXT=1   -> Render exterior views
  RENDER_INT=1   -> Render interior & cutaway views
  RENDER_ONLY=...-> Comma-separated list of specific view names to render
  (default: run full audit + all exterior & interior renders)
"""

import hashlib
import json
import math
import os
import sys
import time
from collections import defaultdict

import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

REPO = "/Users/tobin/Documents/Code/Blender/PurdueMap"
ASSET = "massing_faith_west_community_center_84aa829"
BLEND_PATH = os.path.join(REPO, "modular", "buildings", f"{ASSET}.blend")
OUT_DIR = os.path.join(REPO, "audit", ASSET, "second_pass", "revision_r01")
os.makedirs(OUT_DIR, exist_ok=True)

# Local building frame (matching builder exactly)
OX, OY = -704.9732, 2143.6076
THETA = math.radians(-2.98)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def l2w(u: float, v: float, z: float) -> Vector:
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))


def w2l(p: Vector) -> tuple[float, float, float]:
    dx, dy = p.x - OX, p.y - OY
    return (dx * COS_T + dy * SIN_T, -dx * SIN_T + dy * COS_T, p.z)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ==============================================================================
# 1. SAT COPLANAR OVERLAP CHECK (4 mm & 6 mm)
# ==============================================================================
def _tri_2d_overlap(a0, a1, a2, b0, b1, b2, eps=1e-4):
    # 2D SAT on triangles
    tris = ((a0, a1, a2), (b0, b1, b2))
    for tri in tris:
        for i in range(3):
            p0 = tri[i]
            p1 = tri[(i + 1) % 3]
            ex, ey = p1[0] - p0[0], p1[1] - p0[1]
            nx, ny = -ey, ex
            nl = math.hypot(nx, ny)
            if nl < 1e-9:
                continue
            nx /= nl
            ny /= nl
            da = [t[0] * nx + t[1] * ny for t in tris[0]]
            db = [t[0] * nx + t[1] * ny for t in tris[1]]
            if max(da) <= min(db) + eps or max(db) <= min(da) + eps:
                return False
    # compute approximate overlap area check via centroid/min-overlap
    return True


def run_sat_check(mesh_objs, tol_mm_list=(4.0, 6.0)):
    # Extract all world triangles
    tris = []  # (obj_name, mat_name, n, d, v0, v1, v2, bmin, bmax, area)
    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        me.calc_loop_triangles()
        verts = [mw @ v.co for v in me.vertices]
        mats = [m.name if m else "NONE" for m in me.materials]
        for lt in me.loop_triangles:
            v0, v1, v2 = verts[lt.vertices[0]], verts[lt.vertices[1]], verts[lt.vertices[2]]
            e1, e2 = v1 - v0, v2 - v0
            cr = e1.cross(e2)
            area = 0.5 * cr.length
            if area < 1e-5:
                continue
            n = cr / (2.0 * area)
            d = n.dot(v0)
            bmin = (min(v0.x, v1.x, v2.x), min(v0.y, v1.y, v2.y), min(v0.z, v1.z, v2.z))
            bmax = (max(v0.x, v1.x, v2.x), max(v0.y, v1.y, v2.y), max(v0.z, v1.z, v2.z))
            mname = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
            tris.append((obj.name, mname, n, d, v0, v1, v2, bmin, bmax, area))

    max_tol = max(tol_mm_list) / 1000.0
    # Bucket by quantized normal direction (hemisphere-canonicalized)
    buckets = defaultdict(list)
    for idx, t in enumerate(tris):
        n = t[2]
        # Canonicalize normal sign so opposite normals don't land in same bucket
        qn = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
        buckets[qn].append(idx)

    results = {}
    for tol_mm in tol_mm_list:
        results[f"{int(tol_mm)}mm"] = {
            "diff_mat": 0,
            "cross_obj_same_mat": 0,
            "same_obj_same_mat": 0,
            "top_pairs": defaultdict(int),
            "samples": [],
        }

    # Check within same & neighbor normal buckets (dot > 0.996 -> same-facing coplanar)
    checked_bucket_pairs = set()
    bkeys = list(buckets.keys())
    for k1 in bkeys:
        idxs1 = buckets[k1]
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    k2 = (k1[0] + dx, k1[1] + dy, k1[2] + dz)
                    if k2 not in buckets:
                        continue
                    bp = (k1, k2) if k1 <= k2 else (k2, k1)
                    if bp in checked_bucket_pairs:
                        continue
                    checked_bucket_pairs.add(bp)
                    idxs2 = buckets[k2]
                    same_b = (k1 == k2)

                    # Sort by plane offset d for fast sweep!
                    arr1 = sorted(idxs1, key=lambda i: tris[i][3])
                    arr2 = arr1 if same_b else sorted(idxs2, key=lambda i: tris[i][3])
                    d2_list = [tris[i][3] for i in arr2]

                    import bisect
                    for pos1, i in enumerate(arr1):
                        ti = tris[i]
                        di = ti[3]
                        lo = pos1 + 1 if same_b else bisect.bisect_left(d2_list, di - max_tol - 0.002)
                        hi = bisect.bisect_right(d2_list, di + max_tol + 0.002)
                        ni = ti[2]
                        bmin_i, bmax_i = ti[7], ti[8]

                        for pos2 in range(lo, hi):
                            j = arr2[pos2]
                            tj = tris[j]
                            nj = tj[2]
                            if ni.dot(nj) < 0.995:
                                continue
                            # AABB check with max_tol
                            bmin_j, bmax_j = tj[7], tj[8]
                            if (bmax_i[0] + max_tol < bmin_j[0] or bmax_j[0] + max_tol < bmin_i[0] or
                                bmax_i[1] + max_tol < bmin_j[1] or bmax_j[1] + max_tol < bmin_i[1] or
                                bmax_i[2] + max_tol < bmin_j[2] or bmax_j[2] + max_tol < bmin_i[2]):
                                continue
                            # Plane distance (using midpoint of tj onto plane of ti)
                            cj = (tj[4] + tj[5] + tj[6]) / 3.0
                            ci = (ti[4] + ti[5] + ti[6]) / 3.0
                            pdist = abs((cj - ci).dot(ni))
                            if pdist > max_tol:
                                continue

                            # Project both tris onto tangent plane of ni
                            ref = Vector((0, 0, 1)) if abs(ni.z) < 0.9 else Vector((1, 0, 0))
                            u_ax = ni.cross(ref).normalized()
                            v_ax = ni.cross(u_ax).normalized()
                            a = [((p - ci).dot(u_ax), (p - ci).dot(v_ax)) for p in (ti[4], ti[5], ti[6])]
                            b = [((p - ci).dot(u_ax), (p - ci).dot(v_ax)) for p in (tj[4], tj[5], tj[6])]
                            if not _tri_2d_overlap(a[0], a[1], a[2], b[0], b[1], b[2], eps=0.003):
                                continue

                            if ti[1] != tj[1]:
                                cat = "diff_mat"
                            elif ti[0] != tj[0]:
                                cat = "cross_obj_same_mat"
                            else:
                                cat = "same_obj_same_mat"

                            pk = f"{ti[0]}[{ti[1]}] <-> {tj[0]}[{tj[1]}]" if (ti[0], ti[1]) <= (tj[0], tj[1]) else f"{tj[0]}[{tj[1]}] <-> {ti[0]}[{ti[1]}]"
                            for tol_mm in tol_mm_list:
                                if pdist <= tol_mm / 1000.0:
                                    r = results[f"{int(tol_mm)}mm"]
                                    r[cat] += 1
                                    r["top_pairs"][pk] += 1
                                    if len(r["samples"]) < 30:
                                        lu, lv, lz = w2l((ci + cj) * 0.5)
                                        r["samples"].append({
                                            "pair": pk, "cat": cat,
                                            "dist_mm": round(pdist * 1000.0, 2),
                                            "local_uvz": [round(lu, 2), round(lv, 2), round(lz, 2)],
                                            "n": [round(ni.x, 2), round(ni.y, 2), round(ni.z, 2)],
                                        })

    out = {}
    for k, r in results.items():
        top = sorted(r["top_pairs"].items(), key=lambda kv: -kv[1])[:20]
        out[k] = {
            "diff_mat": r["diff_mat"],
            "cross_obj_same_mat": r["cross_obj_same_mat"],
            "same_obj_same_mat": r["same_obj_same_mat"],
            "total": r["diff_mat"] + r["cross_obj_same_mat"] + r["same_obj_same_mat"],
            "top_pairs": top,
            "samples": r["samples"],
        }
    return out, len(tris)


# ==============================================================================
# 2. INVERTED CLOSED MESH SHELLS CHECK
# ==============================================================================
def run_inverted_shell_check(mesh_objs):
    inverted = []
    total_closed = 0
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
            # BFS connected component via edges
            comp = []
            stack = [f]
            visited.add(f.index)
            while stack:
                cf = stack.pop()
                comp.append(cf)
                for e in cf.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            # Check if closed manifold (every edge has exactly 2 linked faces in comp)
            edges = set()
            is_closed = True
            for cf in comp:
                for e in cf.edges:
                    if len(e.link_faces) != 2:
                        is_closed = False
                        break
                    edges.add(e)
                if not is_closed:
                    break
            if not is_closed or len(comp) < 4:
                continue
            total_closed += 1
            # Compute signed volume relative to local reference vertex (prevents 32-bit float cancellation far from origin!)
            p_ref = comp[0].verts[0].co
            vol = 0.0
            for cf in comp:
                vs = [v.co - p_ref for v in cf.verts]
                v0 = vs[0]
                for i in range(1, len(vs) - 1):
                    vol += v0.dot(vs[i].cross(vs[i + 1])) / 6.0
            if vol < -1e-6:
                c = sum((v.co for cf in comp for v in cf.verts), Vector()) / sum(len(cf.verts) for cf in comp)
                lu, lv, lz = w2l(c)
                inverted.append({
                    "obj": obj.name,
                    "faces": len(comp),
                    "vol": round(vol, 5),
                    "local_uvz": [round(lu, 2), round(lv, 2), round(lz, 2)],
                })
        bm.free()
    return total_closed, inverted


# ==============================================================================
# 3. FLOATING ISLANDS CHECK (>= 18 mm gap to support)
# ==============================================================================
def run_floating_island_check(mesh_objs, gap_thresh=0.018):
    # Build combined BVH of architectural structure + ground + all other meshes
    support_verts = []
    support_polys = []
    obj_tris = {}
    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        me.calc_loop_triangles()
        vs = [mw @ v.co for v in me.vertices]
        ts = [(lt.vertices[0], lt.vertices[1], lt.vertices[2]) for lt in me.loop_triangles]
        obj_tris[obj.name] = (vs, ts)

    # Check every furniture, fixtures, signage, site, rooftop, trim object's connected components
    check_objs = [o for o in mesh_objs if any(k in o.name for k in [
        "Furn", "Site", "Sign", "Roof_Equip", "Cafe_Sculpture", "Trim", "Balc", "Stair", "Int_Door"
    ])]
    # Build full scene BVH excluding self-component by checking per-object against all OTHER objects
    # (and for multi-part furniture inside one mesh, check downward ray & proximity to structure + floor + walls)
    struct_objs = [o for o in mesh_objs if o not in check_objs]
    s_verts = []
    s_tris = []
    for o in struct_objs:
        vs, ts = obj_tris[o.name]
        off = len(s_verts)
        s_verts.extend(vs)
        s_tris.extend([(a + off, b + off, c + off) for a, b, c in ts])
    struct_bvh = BVHTree.FromPolygons(s_verts, s_tris) if s_tris else None

    floating = []
    checked_comps = 0
    for obj in check_objs:
        # Also build BVH of all OTHER check_objs so items resting on tables/plazas count as supported
        other_v = list(s_verts)
        other_t = list(s_tris)
        for o2 in check_objs:
            if o2 is obj:
                continue
            vs2, ts2 = obj_tris[o2.name]
            off = len(other_v)
            other_v.extend(vs2)
            other_t.extend([(a + off, b + off, c + off) for a, b, c in ts2])
        bvh_other = BVHTree.FromPolygons(other_v, other_t) if other_t else struct_bvh

        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()

        visited = set()
        comps = []
        for v in bm.verts:
            if v.index in visited:
                continue
            stack = [v]
            visited.add(v.index)
            cverts = []
            while stack:
                cv = stack.pop()
                cverts.append(cv)
                for e in cv.link_edges:
                    nv = e.other_vert(cv)
                    if nv.index not in visited:
                        visited.add(nv.index)
                        stack.append(nv)
            comps.append(cverts)

        # Build bounding boxes of sibling components in same object (for multi-box tables/chairs/treadmills/benches/letters)
        comp_aabbs = []
        for cv in comps:
            xs = [v.co.x for v in cv]
            ys = [v.co.y for v in cv]
            zs = [v.co.z for v in cv]
            comp_aabbs.append((min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))

        # Union-find components whose AABBs touch/overlap within 15 mm (they form one assembly!)
        n_c = len(comps)
        parent = list(range(n_c))
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        for i in range(n_c):
            a = comp_aabbs[i]
            for j in range(i + 1, n_c):
                b = comp_aabbs[j]
                if (a[1] + 0.015 >= b[0] and b[1] + 0.015 >= a[0] and
                    a[3] + 0.015 >= b[2] and b[3] + 0.015 >= a[2] and
                    a[5] + 0.015 >= b[4] and b[5] + 0.015 >= a[4]):
                    ri, rj = find(i), find(j)
                    if ri != rj:
                        parent[ri] = rj

        groups = defaultdict(list)
        for i in range(n_c):
            groups[find(i)].extend(comps[i])

        for gverts in groups.values():
            checked_comps += 1
            # Min distance from any vertex of this assembly to bvh_other (or Z=0 ground plane)
            min_z = min(v.co.z for v in gverts)
            min_d = abs(min_z) if min_z < 0.02 else 999.0
            # Check exact triangle-triangle intersection/anchoring against support BVH (embedded signs/posts = 0mm gap!)
            if min_d > gap_thresh and bvh_other is not None:
                gv_set = set(v.index for v in gverts)
                g_faces = set()
                for v in gverts:
                    for f in v.link_faces:
                        g_faces.add(f)
                if g_faces:
                    vmap = {}
                    lv = []
                    lt = []
                    for f in g_faces:
                        fvs = []
                        for v in f.verts:
                            if v.index not in vmap:
                                vmap[v.index] = len(lv)
                                lv.append(v.co)
                            fvs.append(vmap[v.index])
                        for k in range(1, len(fvs) - 1):
                            lt.append((fvs[0], fvs[k], fvs[k + 1]))
                    if lt:
                        gbvh = BVHTree.FromPolygons(lv, lt)
                        if bvh_other.overlap(gbvh):
                            min_d = 0.0
            if min_d > gap_thresh and bvh_other is not None:
                # Sample up to 64 extreme + evenly spaced verts
                step = max(1, len(gverts) // 64)
                for v in gverts[::step]:
                    loc, norm, idx, dist = bvh_other.find_nearest(v.co)
                    if dist is not None and dist < min_d:
                        min_d = dist
                        if min_d <= gap_thresh:
                            break
                # Also check 8 extreme verts (min/max x,y,z)
                if min_d > gap_thresh:
                    extremes = [
                        min(gverts, key=lambda v: v.co.x), max(gverts, key=lambda v: v.co.x),
                        min(gverts, key=lambda v: v.co.y), max(gverts, key=lambda v: v.co.y),
                        min(gverts, key=lambda v: v.co.z), max(gverts, key=lambda v: v.co.z),
                    ]
                    for v in extremes:
                        loc, norm, idx, dist = bvh_other.find_nearest(v.co)
                        if dist is not None and dist < min_d:
                            min_d = dist
            if min_d > gap_thresh:
                cx = sum(v.co.x for v in gverts) / len(gverts)
                cy = sum(v.co.y for v in gverts) / len(gverts)
                cz = sum(v.co.z for v in gverts) / len(gverts)
                lu, lv, lz = w2l(Vector((cx, cy, cz)))
                floating.append({
                    "obj": obj.name,
                    "verts": len(gverts),
                    "gap_mm": round(min_d * 1000.0, 1),
                    "local_uvz": [round(lu, 2), round(lv, 2), round(lz, 2)],
                })
        bm.free()

    return checked_comps, floating


# ==============================================================================
# 4. BLOCKED EXTERIOR GLAZING CHECK
# ==============================================================================
def run_blocked_glazing_check(mesh_objs):
    # Build BVH of opaque architectural & furniture meshes (excluding glass and window frames)
    opa_v = []
    opa_t = []
    opa_meta = []  # (obj_name, mat_name) per tri
    glass_panes = []  # (obj_name, center, normal, u_ax, v_ax, hw, hh)

    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        me.calc_loop_triangles()
        vs = [mw @ v.co for v in me.vertices]
        mats = [m.name if m else "NONE" for m in me.materials]
        for lt in me.loop_triangles:
            mname = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
            if mname in ("Ext_Glass", "Ext_Glass_Frosted", "Int_Glass", "Glazing_Clear", "Glazing_Frosted"):
                continue
            off = len(opa_v)
            opa_v.extend([vs[lt.vertices[0]], vs[lt.vertices[1]], vs[lt.vertices[2]]])
            opa_t.append((off, off + 1, off + 2))
            opa_meta.append((obj.name, mname))

        # Collect exterior glass quads
        if ("Glass" in obj.name or "Glazing" in obj.name) and "Int" not in obj.name:
            for p in me.polygons:
                mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
                if mname not in ("Ext_Glass", "Ext_Glass_Frosted", "Glazing_Clear", "Glazing_Frosted"):
                    continue
                pvs = [mw @ me.vertices[vi].co for vi in p.vertices]
                if len(pvs) < 3:
                    continue
                c = sum(pvs, Vector()) / len(pvs)
                n = (mw.to_3x3() @ p.normal).normalized()
                if abs(n.z) > 0.5:
                    continue  # skip thin glass top/bottom edges
                if p.area < 0.12:
                    continue  # skip thin side thickness faces
                glass_panes.append((obj.name, c, n, p.area))

    bvh = BVHTree.FromPolygons(opa_v, opa_t)
    # Deduplicate opposite sides of same double-sided glass box (same center within 8 cm)
    checked = 0
    blocked = []
    seen_centers = []
    for oname, c, n, area in glass_panes:
        # Check outward direction only (away from building interior center)
        # Just test BOTH +n and -n; an unobstructed exterior pane should be clear on BOTH sides
        # (at least 0.35 m clear on each side of the glass box, beyond 0.08 m window mullion depth)
        dup = False
        for sc in seen_centers:
            if (sc - c).length < 0.15:
                dup = True
                break
        if dup:
            continue
        seen_centers.append(c)
        checked += 1
        # Cast ray from c + 0.08*n along +n (check 0.30 m) and from c - 0.08*n along -n (check 0.30 m)
        for sign in (1.0, -1.0):
            orig = c + n * (0.09 * sign)
            hit_loc, hit_n, hit_idx, hit_dist = bvh.ray_cast(orig, n * sign, 0.25)
            if hit_loc is not None:
                h_obj, h_mat = opa_meta[hit_idx]
                # Ignore slender mullions/frames/blinds/railing posts
                if any(k in h_mat for k in ("Frame", "Bronze", "White", "Metal", "Rail")):
                    continue
                lu, lv, lz = w2l(c)
                blocked.append({
                    "glass_obj": oname,
                    "hit_obj": h_obj,
                    "hit_mat": h_mat,
                    "dist_m": round(hit_dist + 0.09, 3),
                    "local_uvz": [round(lu, 2), round(lv, 2), round(lz, 2)],
                })
                break
    return checked, blocked


# ==============================================================================
# 5. MIRRORED UV IMAGE PANELS & FLAT SHADER CHECK
# ==============================================================================
def run_uv_and_shader_checks(mesh_objs):
    # Check flat shaders
    flat_shaders = []
    for mat in bpy.data.materials:
        if mat.name in ("Dots Stroke",):
            continue
        if not mat.node_tree:
            flat_shaders.append(mat.name)
            continue
        nodes = mat.node_tree.nodes
        has_tex_or_proc = any(n.type in (
            "TEX_IMAGE", "TEX_NOISE", "TEX_BRICK", "TEX_WAVE", "TEX_VORONOI",
            "TEX_CHECKER", "TEX_MUSGRAVE", "TEX_GRADIENT", "BUMP", "NORMAL_MAP"
        ) for n in nodes)
        # Allow pure transmissive glass without bump if transmission > 0.5
        bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
        is_glass = False
        if bsdf:
            tw = bsdf.inputs.get("Transmission Weight")
            if tw and tw.default_value > 0.5:
                is_glass = True
            em = bsdf.inputs.get("Emission Strength")
            if em and em.default_value > 1.0:
                is_glass = True
        if not has_tex_or_proc and not is_glass:
            flat_shaders.append(mat.name)

    # Check mirrored UV panels on all faces using Tex_* materials
    mirrored_panels = []
    checked_panels = 0
    for obj in mesh_objs:
        me = obj.data
        if not me.uv_layers.active:
            continue
        uv_layer = me.uv_layers.active.data
        mw = obj.matrix_world
        mats = [m.name if m else "NONE" for m in me.materials]
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            if not mname.startswith("Tex_"):
                continue
            if len(p.loop_indices) < 3:
                continue
            # Skip horizontal floor undersides (only check vertical wall/art/signage panels & top floor faces)
            n = (mw.to_3x3() @ p.normal).normalized()
            if n.z < -0.5:
                continue
            checked_panels += 1
            l0, l1, l2 = p.loop_indices[0], p.loop_indices[1], p.loop_indices[2]
            p0 = mw @ me.vertices[me.loops[l0].vertex_index].co
            p1 = mw @ me.vertices[me.loops[l1].vertex_index].co
            p2 = mw @ me.vertices[me.loops[l2].vertex_index].co
            uv0, uv1, uv2 = uv_layer[l0].uv, uv_layer[l1].uv, uv_layer[l2].uv
            du1, dv1 = uv1.x - uv0.x, uv1.y - uv0.y
            du2, dv2 = uv2.x - uv0.x, uv2.y - uv0.y
            det = du1 * dv2 - du2 * dv1
            if det < -1e-6:
                c = (p0 + p1 + p2) / 3.0
                lu, lv, lz = w2l(c)
                mirrored_panels.append({
                    "obj": obj.name, "mat": mname, "det": round(det, 5),
                    "local_uvz": [round(lu, 2), round(lv, 2), round(lz, 2)],
                })
    return flat_shaders, checked_panels, mirrored_panels


# ==============================================================================
# 6. RUN FULL AUDIT
# ==============================================================================
def run_full_audit():
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)

    scene = bpy.context.scene
    expected_scene = f"Building_{ASSET}"
    expected_coll = f"Asset_{ASSET}"
    expected_root = f"AssetRoot_{ASSET}"

    mesh_objs = [o for o in scene.objects if o.type == "MESH"]
    light_objs = [o for o in scene.objects if o.type == "LIGHT"]
    empty_objs = [o for o in scene.objects if o.type == "EMPTY"]
    root_obj = bpy.data.objects.get(expected_root)

    # Bounds
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_faces = 0
    for o in mesh_objs:
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            mn.x = min(mn.x, w.x); mn.y = min(mn.y, w.y); mn.z = min(mn.z, w.z)
            mx.x = max(mx.x, w.x); mx.y = max(mx.y, w.y); mx.z = max(mx.z, w.z)

    unparented = [o.name for o in scene.objects if o is not root_obj and o.parent is not root_obj]
    visible_lights = [o.name for o in light_objs if getattr(o, "visible_camera", True)]
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.source == "FILE"]
    packed_imgs = [im.name for im in bpy.data.images if im.packed_file is not None]

    sat_res, n_tris = run_sat_check(mesh_objs, tol_mm_list=(4.0, 6.0))
    closed_cnt, inverted_shells = run_inverted_shell_check(mesh_objs)
    checked_islands, floating_islands = run_floating_island_check(mesh_objs, gap_thresh=0.018)
    checked_glazing, blocked_glazing = run_blocked_glazing_check(mesh_objs)
    flat_shaders, checked_panels, mirrored_panels = run_uv_and_shader_checks(mesh_objs)

    report = {
        "asset": ASSET,
        "blend_path": BLEND_PATH,
        "blend_sha256": sha256_file(BLEND_PATH),
        "blend_bytes": os.path.getsize(BLEND_PATH),
        "blender_version": bpy.app.version_string,
        "contract": {
            "scene_name": scene.name,
            "scene_ok": scene.name == expected_scene,
            "collection_ok": expected_coll in bpy.data.collections,
            "root_ok": root_obj is not None and root_obj.matrix_world == Matrix.Identity(4),
            "unparented_count": len(unparented),
            "unparented": unparented[:10],
            "cameras": len(bpy.data.cameras),
            "fonts": len(bpy.data.fonts),
            "curves": len(bpy.data.curves),
            "libraries": len(bpy.data.libraries),
            "objects": len(scene.objects),
            "meshes": len(mesh_objs),
            "lights": len(light_objs),
            "visible_lights": len(visible_lights),
            "packed_images": len(packed_imgs),
            "unpacked_images": len(unpacked_imgs),
            "total_verts": total_verts,
            "total_faces": total_faces,
            "total_tris": n_tris,
        },
        "bounds_world_m": {
            "x": [round(mn.x, 4), round(mx.x, 4)],
            "y": [round(mn.y, 4), round(mx.y, 4)],
            "z": [round(mn.z, 4), round(mx.z, 4)],
            "manifest_ref": {
                "x": [-701.8318, -634.4000],
                "y": [2138.9487, 2225.9788],
                "z": [0.0000, 15.9300],
            },
        },
        "sat_coplanar": sat_res,
        "inverted_closed_shells": {
            "total_closed_components": closed_cnt,
            "inverted_count": len(inverted_shells),
            "samples": inverted_shells[:20],
        },
        "floating_islands_18mm": {
            "checked_assemblies": checked_islands,
            "floating_count": len(floating_islands),
            "samples": floating_islands[:25],
        },
        "blocked_exterior_glazing": {
            "checked_panes": checked_glazing,
            "blocked_count": len(blocked_glazing),
            "samples": blocked_glazing[:20],
        },
        "shaders_and_uv": {
            "total_materials": len(bpy.data.materials),
            "flat_shader_count": len(flat_shaders),
            "flat_shaders": flat_shaders,
            "checked_tex_panels": checked_panels,
            "mirrored_panel_count": len(mirrored_panels),
            "mirrored_panels": mirrored_panels[:20],
        },
        "audit_seconds": round(time.time() - t0, 2),
    }

    rp_path = os.path.join(OUT_DIR, "audit_report.json")
    with open(rp_path, "w") as f:
        json.dump(report, f, indent=2)

    print("=== R196 AUDIT SUMMARY ===")
    print(f"SHA-256: {report['blend_sha256']} ({report['blend_bytes']} bytes)")
    print(f"Contract: scene_ok={report['contract']['scene_ok']} coll_ok={report['contract']['collection_ok']} "
          f"root_ok={report['contract']['root_ok']} unparented={report['contract']['unparented_count']} "
          f"cams={report['contract']['cameras']} fonts={report['contract']['fonts']} curves={report['contract']['curves']} "
          f"packed={report['contract']['packed_images']} unpacked={report['contract']['unpacked_images']} "
          f"vis_lights={report['contract']['visible_lights']}")
    print(f"Bounds: X={report['bounds_world_m']['x']} Y={report['bounds_world_m']['y']} Z={report['bounds_world_m']['z']}")
    for k in ("4mm", "6mm"):
        s = sat_res[k]
        print(f"SAT {k}: diff_mat={s['diff_mat']} cross_same={s['cross_obj_same_mat']} same_same={s['same_obj_same_mat']} (total={s['total']})")
        for pk, cnt in s["top_pairs"][:10]:
            print(f"   {cnt:5d}x {pk}")
    print(f"Inverted closed shells: {len(inverted_shells)} / {closed_cnt}")
    for inv in inverted_shells[:10]:
        print("   INV:", inv)
    print(f"Floating islands (>=18mm): {len(floating_islands)} / {checked_islands}")
    flt_by_obj = defaultdict(list)
    for fl in floating_islands:
        flt_by_obj[fl["obj"]].append(fl)
    for oname, lst in sorted(flt_by_obj.items(), key=lambda kv: -len(kv[1])):
        print(f"   FLT {oname}: {len(lst)}x (e.g. {lst[0]})")
    print(f"Blocked exterior glazing: {len(blocked_glazing)} / {checked_glazing}")
    for bl in blocked_glazing[:10]:
        print("   BLK:", bl)
    print(f"Flat shaders: {len(flat_shaders)} -> {flat_shaders[:10]}")
    print(f"Mirrored Tex_* panels: {len(mirrored_panels)} / {checked_panels}")
    for mp in mirrored_panels[:10]:
        print("   MIR:", mp)
    return report


# ==============================================================================
# 7. CYCLES METAL GPU RENDER SUITE
# ==============================================================================
def setup_render(scene, samples=32, res=(1280, 800), interior=False):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 8 if interior else 6
    scene.cycles.diffuse_bounces = 4 if interior else 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.30 if interior else 0.0


def setup_world_sky(scene, sun_elev_deg=36.0, sun_azim_deg=225.0, strength=0.85):
    w = bpy.data.worlds.new("AuditSky")
    scene.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_azim_deg)
    sky.air_density = 1.15
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_ground_plane(scene):
    # Subtle campus context ground plane at Z=-0.015 (only during exterior renders!)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=240.0)
    me = bpy.data.meshes.new("_RenderGround")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new("_RenderGround", me)
    obj.location = l2w(34.0, 40.0, -0.02)
    scene.collection.objects.link(obj)
    mat = bpy.data.materials.new("_RenderGroundMat")
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.22, 0.10, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    obj.data.materials.append(mat)
    return obj


def make_camera(scene, name, loc_uvz, tgt_uvz, lens=28.0, ortho_scale=None):
    cam_data = bpy.data.cameras.new(name)
    cam_data.clip_start = 0.08
    cam_data.clip_end = 500.0
    if ortho_scale is not None:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.lens = lens
    cam_obj = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam_obj)
    loc = l2w(*loc_uvz)
    tgt = l2w(*tgt_uvz)
    cam_obj.location = loc
    direction = (tgt - loc).normalized()
    up = Vector((0, 0, 1)) if abs(direction.z) < 0.98 else Vector((0, 1, 0))
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if abs(direction.z) >= 0.98:
        # Align top of ortho camera with building +V (North)
        cam_obj.rotation_euler = (0.0, 0.0, THETA)
    scene.camera = cam_obj
    return cam_obj


def render_views(render_ext=True, render_int=True, only_set=None):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    rendered = []

    ext_views = [
        # (name, cam_uvz, tgt_uvz, lens, ortho, sun_elev, sun_azim, desc)
        ("ext_hero_sw", (-26.0, -14.0, 24.0), (34.0, 42.0, 6.0), 32.0, None, 38.0, 215.0,
         "SW elevated oblique hero matching titan_aerial_oblique.jpg"),
        ("ext_hero_se", (105.0, -18.0, 24.0), (42.0, 38.0, 6.5), 32.0, None, 36.0, 145.0,
         "SE elevated oblique showing East rotunda, SE preschool tower & balconies"),
        ("ext_hero_nw", (-30.0, 110.0, 22.0), (28.0, 52.0, 5.5), 32.0, None, 35.0, 240.0,
         "NW oblique showing Cafe Literato, patio sculpture, Gym clerestory & North housing"),
        ("ext_hero_ne", (105.0, 112.0, 24.0), (40.0, 48.0, 6.5), 32.0, None, 35.0, 130.0,
         "NE oblique showing North & East housing wings and Main Entrance"),
        ("ext_elev_west", (-38.0, 42.0, 6.5), (26.0, 44.0, 6.2), 34.0, None, 32.0, 245.0,
         "West elevation matching kjg_exterior_01.jpg"),
        ("ext_elev_east", (112.0, 42.0, 6.5), (54.0, 42.0, 6.5), 34.0, None, 32.0, 115.0,
         "East elevation matching kjg_photo_05.jpg"),
        ("ext_elev_north", (32.0, 128.0, 7.5), (32.0, 76.0, 6.5), 34.0, None, 30.0, 200.0,
         "North elevation along Northwestern Ave"),
        ("ext_elev_south", (49.0, -56.0, 8.0), (49.0, 14.0, 6.5), 34.0, None, 38.0, 180.0,
         "South elevation showing playground, SW brick tower & recessed south court"),
        ("ext_roof_ortho", (34.4, 41.2, 125.0), (34.4, 41.2, 0.0), 50.0, 114.0, 55.0, 210.0,
         "Top-down orthographic roof plan matching esri_z19_closeup.png"),
        ("ext_closeup_cafe_patio", (-8.0, 42.0, 3.2), (14.5, 62.0, 3.6), 30.0, None, 34.0, 235.0,
         "Closeup of Cafe Literato patio, orange CA/FE sculpture, umbrellas & Gym entrance"),
        ("ext_closeup_fitness_curve", (6.0, 18.0, 3.0), (24.0, 35.0, 3.4), 30.0, None, 36.0, 225.0,
         "Closeup of curved Fitness glazing, gold FITNESS sign, roof terrace railing & SW balconies"),
        ("ext_closeup_east_rotunda", (76.0, 38.0, 3.4), (56.0, 45.0, 3.8), 32.0, None, 34.0, 125.0,
         "Closeup of East curved MAIN ENTRANCE brick rotunda & SE Preschool entrance"),
        ("ext_closeup_sw_playground", (10.0, -4.0, 4.2), (27.0, 16.0, 2.2), 30.0, None, 38.0, 210.0,
         "Closeup of white-fenced SW Preschool Playground & playset"),
    ]

    int_views = [
        # (name, cam_uvz, tgt_uvz, lens, exposure, desc)
        ("int_01_cafe_literato", (3.2, 66.2, 1.85), (14.5, 76.5, 1.55), 22.0, 0.35,
         "L1 Cafe Literato: espresso bar, brick pizza oven, chalkboard menu & seating"),
        ("int_02_gymnasium", (17.2, 44.8, 2.40), (33.5, 60.5, 2.20), 22.0, 0.30,
         "L1 Full-size Basketball Gymnasium: hardwood court, hoops, scoreboard, bleachers & trusses"),
        ("int_03_fitness_center", (33.6, 40.8, 1.85), (20.5, 32.5, 1.30), 22.0, 0.25,
         "L1 Curved Fitness Center: treadmills along curved glass, weight benches & spiral ducts"),
        ("int_04_main_lobby_rotunda", (52.0, 46.6, 1.95), (39.0, 44.5, 1.65), 21.0, 0.35,
         "L1 Main Entrance Lobby & Curved Rotunda: coffered ceiling, gold chandelier, seating & signage"),
        ("int_05_study_lounge_fireplace", (21.5, 65.5, 1.90), (35.5, 72.5, 1.55), 22.0, 0.35,
         "L1 Student Study Lounge / Fireplace Great Room: brass ring chandeliers, mosaic fireplace & wingbacks"),
        ("int_06_multipurpose_room", (58.2, 66.2, 1.90), (46.5, 74.5, 1.55), 22.0, 0.35,
         "L1 PBF Multipurpose Room: meeting tables, presentation display & enclosed stairwell shaft"),
        ("int_07_preschool_classroom", (35.8, 13.5, 1.75), (45.2, 22.8, 1.25), 22.0, 0.35,
         "L1 Preschool Classroom: purple/orange/cream checkerboard VCT, kid tables, cubbies & ABC chart"),
        ("int_08_l1_restroom", (47.2, 55.2, 1.65), (51.8, 56.3, 1.15), 21.0, 0.35,
         "L1 Restroom: ceramic tile, vanity, mirror, stall partition & ADA grab bars"),
        ("int_09_l2_apartment_living", (46.2, 42.6, 5.65), (50.2, 50.2, 4.90), 21.0, 0.35,
         "L2 Student Apartment Suite A: living sofa, dining set, kitchen, bed & balcony door"),
        ("int_10_l2_apartment_bedroom", (42.5, 13.5, 5.65), (36.8, 4.5, 4.85), 21.0, 0.35,
         "L2 Student Apartment Suite E: furnished 4BR living, dining, kitchen, bedroom & study desk"),
        ("int_11_corridor_stairwell", (44.2, 25.0, 5.75), (44.2, 62.0, 5.55), 22.0, 0.35,
         "L2 Central Residential Corridor: warm ceiling lighting, oak apartment doors & EXIT signage"),
    ]

    cutaway_views = [
        # (name, z_cut, cam_uvz, tgt_uvz, ortho_scale, desc)
        ("int_00a_cutaway_f1", 3.40, (34.4, 41.2, 95.0), (34.4, 41.2, 1.5), 90.0,
         "L1 Community Level floorplan cutaway (Cafe, Gym, Fitness, Lobby, Lounge, Preschool)"),
        ("int_00b_cutaway_f2", 6.95, (44.0, 41.0, 95.0), (44.0, 41.0, 5.2), 86.0,
         "L2 Student Housing floorplan cutaway (apartments, central spine corridor, 2 stairwells)"),
        ("int_00c_cutaway_f4", 13.10, (44.0, 41.0, 95.0), (44.0, 41.0, 11.4), 86.0,
         "L4 Top Student Housing floorplan cutaway"),
    ]

    if render_ext:
        gnd = add_ground_plane(scene)
        setup_render(scene, samples=32, res=(1280, 800), interior=False)
        for name, loc, tgt, lens, ortho, se, sa, desc in ext_views:
            if only_set and name not in only_set:
                continue
            setup_world_sky(scene, sun_elev_deg=se, sun_azim_deg=sa, strength=0.09)
            cam = make_camera(scene, f"Cam_{name}", loc, tgt, lens=lens, ortho_scale=ortho)
            out_path = os.path.join(OUT_DIR, f"{name}.png")
            scene.render.filepath = out_path
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"RENDERED {name}.png in {time.time() - t1:.1f}s")
            rendered.append({"file": f"{name}.png", "type": "exterior", "desc": desc})
            bpy.data.objects.remove(cam, do_unlink=True)
        bpy.data.objects.remove(gnd, do_unlink=True)

    if render_int:
        setup_render(scene, samples=36, res=(1280, 800), interior=True)
        setup_world_sky(scene, sun_elev_deg=34.0, sun_azim_deg=220.0, strength=0.08)
        for name, loc, tgt, lens, exp, desc in int_views:
            if only_set and name not in only_set:
                continue
            scene.view_settings.exposure = exp
            cam = make_camera(scene, f"Cam_{name}", loc, tgt, lens=lens)
            out_path = os.path.join(OUT_DIR, f"{name}.png")
            scene.render.filepath = out_path
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"RENDERED {name}.png in {time.time() - t1:.1f}s")
            rendered.append({"file": f"{name}.png", "type": "interior", "desc": desc})
            bpy.data.objects.remove(cam, do_unlink=True)

        # Cutaway renders: reopen fresh per cutaway and bisect/delete geometry above z_cut
        for name, z_cut, loc, tgt, oscale, desc in cutaway_views:
            if only_set and name not in only_set:
                continue
            bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
            scene = bpy.context.scene
            setup_render(scene, samples=28, res=(1280, 1280), interior=True)
            setup_world_sky(scene, sun_elev_deg=65.0, sun_azim_deg=200.0, strength=0.09)
            scene.view_settings.exposure = -0.10
            for obj in list(scene.objects):
                if obj.type != "MESH":
                    continue
                if any(k in obj.name for k in ("Roof", "Ceiling")):
                    # Check if entirely above z_cut - 0.1
                    mw = obj.matrix_world
                    zmin = min((mw @ v.co).z for v in obj.data.vertices) if obj.data.vertices else 999
                    if zmin >= z_cut - 0.50:
                        obj.hide_render = True
                        continue
                bm = bmesh.new()
                bm.from_mesh(obj.data)
                bm.transform(obj.matrix_world)
                # Remove faces whose average Z > z_cut (clean plan cut)
                del_f = [f for f in bm.faces if (sum(v.co.z for v in f.verts) / len(f.verts)) > z_cut]
                if del_f:
                    bmesh.ops.delete(bm, geom=del_f, context="FACES")
                bm.transform(obj.matrix_world.inverted())
                bm.to_mesh(obj.data)
                bm.free()
                obj.data.update()
            cam = make_camera(scene, f"Cam_{name}", loc, tgt, ortho_scale=oscale)
            out_path = os.path.join(OUT_DIR, f"{name}.png")
            scene.render.filepath = out_path
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"RENDERED {name}.png in {time.time() - t1:.1f}s")
            rendered.append({"file": f"{name}.png", "type": "cutaway", "desc": desc})

    return rendered


def main():
    audit_only = os.environ.get("AUDIT_ONLY", "0") == "1"
    only_env = os.environ.get("RENDER_ONLY", "").strip()
    only_set = set(s.strip() for s in only_env.split(",") if s.strip()) if only_env else None
    render_ext = os.environ.get("RENDER_EXT", "1") == "1"
    render_int = os.environ.get("RENDER_INT", "1") == "1"

    report = None
    if not only_set:
        report = run_full_audit()
    if audit_only:
        return

    rendered = render_views(render_ext=render_ext, render_int=render_int, only_set=only_set)

    # Update metadata.json
    meta_path = os.path.join(OUT_DIR, "metadata.json")
    existing = {}
    if os.path.exists(meta_path):
        try:
            with open(meta_path) as f:
                existing = json.load(f)
        except Exception:
            pass
    prev_views = {v["file"]: v for v in existing.get("rendered_views", [])}
    for v in rendered:
        prev_views[v["file"]] = v
    if report is None and os.path.exists(os.path.join(OUT_DIR, "audit_report.json")):
        with open(os.path.join(OUT_DIR, "audit_report.json")) as f:
            report = json.load(f)
    meta = {
        "asset": ASSET,
        "revision": "revision_r01",
        "blend_path": f"modular/buildings/{ASSET}.blend",
        "blend_sha256": sha256_file(BLEND_PATH),
        "blend_bytes": os.path.getsize(BLEND_PATH),
        "blender_version": bpy.app.version_string,
        "render_engine": "CYCLES_METAL_GPU_OIDN",
        "rendered_views": sorted(prev_views.values(), key=lambda x: x["file"]),
        "audit_summary": {
            "sat_4mm": report["sat_coplanar"]["4mm"]["total"] if report else None,
            "sat_6mm": report["sat_coplanar"]["6mm"]["total"] if report else None,
            "inverted_closed_shells": report["inverted_closed_shells"]["inverted_count"] if report else None,
            "floating_islands_18mm": report["floating_islands_18mm"]["floating_count"] if report else None,
            "blocked_exterior_glazing": report["blocked_exterior_glazing"]["blocked_count"] if report else None,
            "flat_shaders": report["shaders_and_uv"]["flat_shader_count"] if report else None,
            "mirrored_panels": report["shaders_and_uv"]["mirrored_panel_count"] if report else None,
        },
    }
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)
    print(f"WROTE metadata.json ({len(meta['rendered_views'])} views)")


if __name__ == "__main__":
    main()
