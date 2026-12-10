#!/usr/bin/env python3
"""
Verifier-parity fresh-open Blender 5.3.1 audit + 34-view Cycles Metal GPU render suite
(26 standard views + 8 exact 1:1 re-renders of all review_r01 verifier probes)
for R208 Convergence Center for Innovation and Collaboration (convergence_center) revision_r02.

Usage:
  /opt/homebrew/bin/blender --background --python audit/convergence_center/second_pass/revision_r02/render_and_verify.py -- --audit-only
  /opt/homebrew/bin/blender --background --python audit/convergence_center/second_pass/revision_r02/render_and_verify.py
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import time
from collections import defaultdict, deque
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
ASSET_PATH = REPO / "modular" / "buildings" / "convergence_center.blend"
OUT_DIR = REPO / "audit" / "convergence_center" / "second_pass" / "revision_r02"
EXT_DIR = OUT_DIR / "renders_exterior"
INT_DIR = OUT_DIR / "renders_interior"

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
AUDIT_ONLY = "--audit-only" in ARGV
ONLY_VIEWS = [a.split("=", 1)[1] for a in ARGV if a.startswith("--only=")]
ONLY_SET = set(ONLY_VIEWS[0].split(",")) if ONLY_VIEWS else None


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# =============================================================================
# 1. STRICT 2D-CLIPPED SAME-FACING BVH SAT (4mm & 6mm)
# =============================================================================
def _poly_clip_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        denom = dx1 * dy2 - dy1 * dx2
        if abs(denom) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / denom
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    out = list(subject)
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        inp = out
        out = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(intersect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(intersect(s, e, a, b))
            s = e
    return out


def _poly_area_2d(pts) -> float:
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)


def _ensure_ccw_2d(pts):
    if len(pts) < 3:
        return pts
    s = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        s += x1 * y2 - x2 * y1
    return pts if s >= 0 else list(reversed(pts))


def _project_basis(n: Vector):
    up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    u = n.cross(up).normalized()
    v = n.cross(u).normalized()
    return u, v


def run_sat_audit(mesh_objs, eps_list=(0.004, 0.006), min_area=0.0020):
    polys = []
    for obj in mesh_objs:
        me = obj.data
        mw = obj.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        verts_w = [mw @ v.co for v in me.vertices]
        mats = [m.name if m else "<none>" for m in me.materials]
        for p in me.polygons:
            if p.area < 1e-6:
                continue
            pts = [verts_w[vi] for vi in p.vertices]
            n = (nm @ p.normal).normalized()
            d = n.dot(pts[0])
            xs = [v.x for v in pts]
            ys = [v.y for v in pts]
            zs = [v.z for v in pts]
            mname = mats[p.material_index] if p.material_index < len(mats) else "<none>"
            polys.append((
                obj.name, mname, n, d, pts,
                (min(xs), min(ys), min(zs)),
                (max(xs), max(ys), max(zs)),
                p.area,
            ))

    buckets = defaultdict(list)
    for idx, rec in enumerate(polys):
        n = rec[2]
        key = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
        buckets[key].append(idx)

    results = {}
    for eps in eps_list:
        diff_mat, cross_obj, same_obj = [], [], []
        for key, idxs in buckets.items():
            if len(idxs) < 2:
                continue
            idxs_sorted = sorted(idxs, key=lambda i: polys[i][3])
            n_ref = polys[idxs_sorted[0]][2]
            u_ax, v_ax = _project_basis(n_ref)
            p2d_cache = {}

            def get_2d(i):
                if i not in p2d_cache:
                    pts = polys[i][4]
                    p2d_cache[i] = _ensure_ccw_2d([(p.dot(u_ax), p.dot(v_ax)) for p in pts])
                return p2d_cache[i]

            m = len(idxs_sorted)
            for a_pos in range(m):
                ia = idxs_sorted[a_pos]
                oa, ma, na, da, ptsa, mna, mxa, _ = polys[ia]
                for b_pos in range(a_pos + 1, m):
                    ib = idxs_sorted[b_pos]
                    ob, mb, nb, db, ptsb, mnb, mxb, _ = polys[ib]
                    if db - da > eps:
                        break
                    if na.dot(nb) < 0.995:
                        continue
                    if (mxa[0] + eps < mnb[0] or mxb[0] + eps < mna[0] or
                        mxa[1] + eps < mnb[1] or mxb[1] + eps < mna[1] or
                        mxa[2] + eps < mnb[2] or mxb[2] + eps < mna[2]):
                        continue
                    clip = _poly_clip_2d(get_2d(ia), get_2d(ib))
                    ov = _poly_area_2d(clip)
                    if ov >= min_area:
                        ctr = sum(ptsa, Vector((0, 0, 0))) / len(ptsa)
                        item = {
                            "obj_a": oa, "mat_a": ma,
                            "obj_b": ob, "mat_b": mb,
                            "area_cm2": round(ov * 1e4, 1),
                            "dist_mm": round(abs(db - da) * 1000.0, 2),
                            "pos": [round(ctr.x, 3), round(ctr.y, 3), round(ctr.z, 3)],
                            "n": [round(na.x, 2), round(na.y, 2), round(na.z, 2)],
                        }
                        if ma != mb:
                            diff_mat.append(item)
                        if oa != ob:
                            cross_obj.append(item)
                        else:
                            same_obj.append(item)

        grp = defaultdict(list)
        for it in cross_obj + same_obj:
            k = f"{it['obj_a']}:{it['mat_a']} <-> {it['obj_b']}:{it['mat_b']} n={it['n']}"
            grp[k].append(it)
        top_groups = sorted(
            [{"key": k, "count": len(v), "max_cm2": max(x["area_cm2"] for x in v), "sample_pos": v[0]["pos"], "dist_mm": v[0]["dist_mm"]}
             for k, v in grp.items()],
            key=lambda x: (-x["count"], -x["max_cm2"])
        )
        tag = f"{int(round(eps * 1000))}mm"
        results[tag] = {
            "diff_mat": len(diff_mat),
            "cross_obj": len(cross_obj),
            "same_obj": len(same_obj),
            "top_groups": top_groups[:30],
        }
    return results


# =============================================================================
# 2. MESH INTEGRITY & FLOATING COMPONENTS (>18mm)
# =============================================================================
def run_mesh_integrity_audit(mesh_objs):
    total_shells = 0
    inverted_shells = []
    non_manifold_edges = 0
    smooth_box_faces = 0
    for obj in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        non_manifold_edges += sum(1 for e in bm.edges if len(e.link_faces) != 2)
        for f in bm.faces:
            if f.smooth:
                for e in f.edges:
                    if len(e.link_faces) == 2:
                        f0, f1 = e.link_faces
                        if f0.normal.dot(f1.normal) < 0.25 and f0.smooth and f1.smooth:
                            smooth_box_faces += 1
                            break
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
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            q.append(nf)
            if not all(len(e.link_faces) == 2 for cf in comp for e in cf.edges):
                continue
            total_shells += 1
            verts_c = list({v for cf in comp for v in cf.verts})
            ctr = sum((v.co for v in verts_c), Vector((0, 0, 0))) / max(1, len(verts_c))
            vol = 0.0
            for cf in comp:
                vs = [v.co - ctr for v in cf.verts]
                v0 = vs[0]
                for k in range(1, len(vs) - 1):
                    vol += v0.dot(vs[k].cross(vs[k + 1])) / 6.0
            if vol < -1e-9:
                inverted_shells.append({"obj": obj.name, "vol": round(vol, 6), "ctr": [round(ctr.x, 3), round(ctr.y, 3), round(ctr.z, 3)]})
        bm.free()
    return {
        "total_closed_shells": total_shells,
        "inverted_shells": len(inverted_shells),
        "inverted_samples": inverted_shells[:10],
        "non_manifold_edges": non_manifold_edges,
        "smooth_90deg_faces": smooth_box_faces,
    }


def run_floating_audit(mesh_objs, thresh=0.018):
    comps = []
    for obj in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        mats = [m.name if m else "<none>" for m in obj.data.materials]
        visited = set()
        for f in bm.faces:
            if f.index in visited:
                continue
            cfaces = []
            q = deque([f])
            visited.add(f.index)
            while q:
                cur = q.popleft()
                cfaces.append(cur)
                for v in cur.verts:
                    for nf in v.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            q.append(nf)
            vmap = {}
            cverts, ctris = [], []
            for cf in cfaces:
                fvs = []
                for v in cf.verts:
                    if v.index not in vmap:
                        vmap[v.index] = len(cverts)
                        cverts.append(v.co.copy())
                    fvs.append(vmap[v.index])
                for k in range(1, len(fvs) - 1):
                    ctris.append((fvs[0], fvs[k], fvs[k + 1]))
            xs = [v.x for v in cverts]; ys = [v.y for v in cverts]; zs = [v.z for v in cverts]
            mname = mats[cfaces[0].material_index] if cfaces[0].material_index < len(mats) else "<none>"
            comps.append({
                "id": len(comps), "obj": obj.name, "mat": mname,
                "verts": cverts, "tris": ctris,
                "bvh": BVHTree.FromPolygons(cverts, ctris),
                "mn": (min(xs), min(ys), min(zs)), "mx": (max(xs), max(ys), max(zs)),
            })
        bm.free()

    CELL = 2.0
    grid = defaultdict(list)
    for c in comps:
        x0, y0, z0 = int(math.floor((c["mn"][0] - thresh) / CELL)), int(math.floor((c["mn"][1] - thresh) / CELL)), int(math.floor((c["mn"][2] - thresh) / CELL))
        x1, y1, z1 = int(math.floor((c["mx"][0] + thresh) / CELL)), int(math.floor((c["mx"][1] + thresh) / CELL)), int(math.floor((c["mx"][2] + thresh) / CELL))
        for gx in range(x0, x1 + 1):
            for gy in range(y0, y1 + 1):
                for gz in range(z0, z1 + 1):
                    grid[(gx, gy, gz)].append(c["id"])

    def comps_touch(ca, cb) -> bool:
        if ca["bvh"].overlap(cb["bvh"]):
            return True
        for src, dst in ((ca, cb), (cb, ca)):
            bvh_d = dst["bvh"]
            for v in src["verts"]:
                loc, _, _, dist = bvh_d.find_nearest(v, thresh)
                if loc is not None and dist <= thresh:
                    return True
            if len(src["tris"]) <= 48:
                vs = src["verts"]
                for i0, i1, i2 in src["tris"]:
                    ctr = (vs[i0] + vs[i1] + vs[i2]) / 3.0
                    loc, _, _, dist = bvh_d.find_nearest(ctr, thresh)
                    if loc is not None and dist <= thresh:
                        return True
        return False

    grounded = set()
    q = deque()
    for c in comps:
        if c["mn"][2] <= 0.05:
            grounded.add(c["id"])
            q.append(c["id"])

    checked_pairs = set()
    while q:
        cid = q.popleft()
        ca = comps[cid]
        x0, y0, z0 = int(math.floor((ca["mn"][0] - thresh) / CELL)), int(math.floor((ca["mn"][1] - thresh) / CELL)), int(math.floor((ca["mn"][2] - thresh) / CELL))
        x1, y1, z1 = int(math.floor((ca["mx"][0] + thresh) / CELL)), int(math.floor((ca["mx"][1] + thresh) / CELL)), int(math.floor((ca["mx"][2] + thresh) / CELL))
        cand = set()
        for gx in range(x0, x1 + 1):
            for gy in range(y0, y1 + 1):
                for gz in range(z0, z1 + 1):
                    cand.update(grid[(gx, gy, gz)])
        for oid in cand:
            if oid in grounded:
                continue
            cb = comps[oid]
            if (ca["mx"][0] + thresh < cb["mn"][0] or cb["mx"][0] + thresh < ca["mn"][0] or
                ca["mx"][1] + thresh < cb["mn"][1] or cb["mx"][1] + thresh < ca["mn"][1] or
                ca["mx"][2] + thresh < cb["mn"][2] or cb["mx"][2] + thresh < ca["mn"][2]):
                continue
            pair = (min(cid, oid), max(cid, oid))
            if pair in checked_pairs:
                continue
            checked_pairs.add(pair)
            if comps_touch(ca, cb):
                grounded.add(oid)
                q.append(oid)

    floating = []
    if len(grounded) < len(comps):
        g_verts, g_tris = [], []
        for gid in grounded:
            c = comps[gid]
            off = len(g_verts)
            g_verts.extend(c["verts"])
            g_tris.extend([(a + off, b + off, d + off) for a, b, d in c["tris"]])
        g_bvh = BVHTree.FromPolygons(g_verts, g_tris)
        for c in comps:
            if c["id"] not in grounded:
                best = 999.0
                for v in c["verts"]:
                    _, _, _, dist = g_bvh.find_nearest(v)
                    if dist is not None and dist < best:
                        best = dist
                floating.append({
                    "obj": c["obj"], "mat": c["mat"], "gap_mm": round(best * 1000.0, 1),
                    "mn": [round(v, 3) for v in c["mn"]], "mx": [round(v, 3) for v in c["mx"]],
                })
        floating.sort(key=lambda x: -x["gap_mm"])

    fgrp = defaultdict(list)
    for it in floating:
        fgrp[f"{it['obj']}:{it['mat']}"].append(it)
    fl_groups = sorted(
        [{"key": k, "count": len(v), "max_gap_mm": max(x["gap_mm"] for x in v), "sample_mn": v[0]["mn"], "sample_mx": v[0]["mx"]}
         for k, v in fgrp.items()],
        key=lambda x: (-x["count"], -x["max_gap_mm"])
    )
    return {
        "total_components": len(comps),
        "grounded_components": len(grounded),
        "floating_gt_18mm": len(floating),
        "floating_groups": fl_groups[:25],
    }


# =============================================================================
# 3. GLAZING, SKY LEAKS, UV ORIENTATION, SHADERS & FORENSIC VERTICAL CIRCULATION
# =============================================================================
def run_glazing_lighting_and_circulation_audit(scene, mesh_objs, light_objs):
    op_verts, op_tris, op_meta = [], [], []
    for obj in mesh_objs:
        me = obj.data
        mw = obj.matrix_world
        mats = [m.name if m else "<none>" for m in me.materials]
        verts_w = [mw @ v.co for v in me.vertices]
        off = len(op_verts)
        op_verts.extend(verts_w)
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else "<none>"
            if "Glass" in mname or "Perf_Screen" in mname or "Perf_Metal_Screen" in mname:
                continue
            vs = list(p.vertices)
            for k in range(1, len(vs) - 1):
                op_tris.append((off + vs[0], off + vs[k], off + vs[k + 1]))
                op_meta.append((obj.name, mname))
    op_bvh = BVHTree.FromPolygons(op_verts, op_tris)

    ext_panes = 0
    blocked_panes = []
    for obj in mesh_objs:
        if "Glazing" not in obj.name and "Curtain" not in obj.name:
            continue
        me = obj.data
        mw = obj.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else "<none>" for m in me.materials]
        verts_w = [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else "<none>"
            if mname != "CONV_Exterior_Curtain_Glass" or p.area < 0.30:
                continue
            n = (nm @ p.normal).normalized()
            if abs(n.z) > 0.3:
                continue
            ctr = sum((verts_w[vi] for vi in p.vertices), Vector((0, 0, 0))) / len(p.vertices)
            hit_out, _, _, _ = op_bvh.ray_cast(ctr + n * 0.04, n, 0.35)
            hit_in, _, idx_in, d_in = op_bvh.ray_cast(ctr - n * 0.05, -n, 0.35)
            if hit_out is None:
                ext_panes += 1
                if hit_in is not None:
                    ho, hm = op_meta[idx_in]
                    blocked_panes.append({"pos": [round(ctr.x, 2), round(ctr.y, 2), round(ctr.z, 2)], "blocker": f"{ho}:{hm}", "dist_m": round(d_in, 3)})

    sky_leaks = []
    visible_lights = []
    for lt in light_objs:
        if lt.visible_camera or lt.visible_glossy:
            visible_lights.append(lt.name)
        pos = lt.matrix_world.translation
        hit, _, _, _ = op_bvh.ray_cast(pos + Vector((0, 0, 0.02)), Vector((0, 0, 1)), 30.0)
        if hit is None:
            sky_leaks.append({"light": lt.name, "pos": [round(pos.x, 2), round(pos.y, 2), round(pos.z, 2)]})

    mirrored_uvs = []
    for obj in mesh_objs:
        me = obj.data
        if not me.uv_layers:
            continue
        uv_layer = me.uv_layers.active.data
        mw = obj.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m for m in me.materials]
        for p in me.polygons:
            if p.material_index >= len(mats) or mats[p.material_index] is None:
                continue
            mat = mats[p.material_index]
            if not any(k in mat.name for k in ("Sign_", "Art_", "Elev_")):
                continue
            if p.area < 0.02 or len(p.loop_indices) < 3:
                continue
            n = (nm @ p.normal).normalized()
            if abs(n.z) > 0.5:
                continue
            right_v = Vector((0, 0, 1)).cross(n).normalized()
            up_v = Vector((0, 0, 1))
            loops = list(p.loop_indices)
            p0 = mw @ me.vertices[me.loops[loops[0]].vertex_index].co
            p1 = mw @ me.vertices[me.loops[loops[1]].vertex_index].co
            p2 = mw @ me.vertices[me.loops[loops[2]].vertex_index].co
            uv0, uv1, uv2 = uv_layer[loops[0]].uv, uv_layer[loops[1]].uv, uv_layer[loops[2]].uv
            r1, z1 = (p1 - p0).dot(right_v), (p1 - p0).dot(up_v)
            r2, z2 = (p2 - p0).dot(right_v), (p2 - p0).dot(up_v)
            det = r1 * z2 - r2 * z1
            if abs(det) < 1e-6:
                continue
            du_dr = ((uv1.x - uv0.x) * z2 - (uv2.x - uv0.x) * z1) / det
            dv_dz = (r1 * (uv2.y - uv0.y) - r2 * (uv1.y - uv0.y)) / det
            if du_dr < -1e-4 or dv_dz < -1e-4:
                mirrored_uvs.append({"obj": obj.name, "mat": mat.name, "n": [round(n.x, 2), round(n.y, 2)]})

    flat_shaders = [m.name for m in bpy.data.materials if m.users > 0 and (not m.use_nodes or len(m.node_tree.nodes) <= 2)]

    # ---- FORENSIC VERTICAL CIRCULATION CHECK (EXACT VERIFIER-2 PARITY FOR F01!) ----
    deps = bpy.context.evaluated_depsgraph_get()

    def hit_mat(obj, poly_idx):
        if obj and obj.type == "MESH" and poly_idx < len(obj.data.polygons):
            mi = obj.data.polygons[poly_idx].material_index
            if mi < len(obj.data.materials) and obj.data.materials[mi]:
                return obj.data.materials[mi].name
        return "<none>"

    tread_boxes = []
    for obj in mesh_objs:
        if "Interior" not in obj.name:
            continue
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        mats = [m.name if m else "<none>" for m in obj.data.materials]
        visited = set()
        for f in bm.faces:
            if f.index in visited:
                continue
            mname = mats[f.material_index] if f.material_index < len(mats) else "<none>"
            if mname != "CONV_Honey_Oak_Wood":
                continue
            comp = []
            q = deque([f])
            visited.add(f.index)
            while q:
                cur = q.popleft()
                comp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            q.append(nf)
            vs = [v.co for cf in comp for v in cf.verts]
            xs = [p.x for p in vs]; ys = [p.y for p in vs]; zs = [p.z for p in vs]
            cx, cy, cz = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2
            if 4.0 <= cx <= 14.0 and -26.0 <= cy <= -20.0 and 0.0 <= cz <= 4.6:
                tread_boxes.append({"x": [round(min(xs), 3), round(max(xs), 3)], "y": [round(min(ys), 3), round(max(ys), 3)], "z": [round(min(zs), 3), round(max(zs), 3)]})
        bm.free()
    tread_boxes.sort(key=lambda b: b["z"][0])

    stair_ceil_blocks = []
    for tb in tread_boxes:
        cx, cy = 0.5 * (tb["x"][0] + tb["x"][1]), 0.5 * (tb["y"][0] + tb["y"][1])
        ok, loc, _, idx, obj, _ = scene.ray_cast(deps, Vector((cx, cy, tb["z"][1] + 0.05)), Vector((0, 0, 1)), distance=5.0)
        if ok:
            headroom = round(loc.z - tb["z"][1], 3)
            if headroom < 2.05:
                stair_ceil_blocks.append({"tread_z": tb["z"][1], "hit_z": round(loc.z, 3), "headroom_m": headroom, "hit_mat": hit_mat(obj, idx)})

    lowest_gap_m = None
    if tread_boxes:
        tb0 = tread_boxes[0]
        ok, loc, _, _, _, _ = scene.ray_cast(deps, Vector((0.5 * (tb0["x"][0] + tb0["x"][1]), 0.5 * (tb0["y"][0] + tb0["y"][1]), tb0["z"][0] - 0.005)), Vector((0, 0, -1)), distance=1.0)
        if ok:
            lowest_gap_m = round(tb0["z"][0] - loc.z, 3)

    # 2F guardrail check around feature stair cutout (South, North, West at rail/cable heights)
    guard_hits = 0
    for t in range(10):
        x = 6.5 + 6.0 * (t / 9.0)
        for y0, dy in ((-23.8, 1.0), (-20.2, -1.0)):
            for rz in (5.07, 5.27, 5.50):
                ok, _, _, _, obj, _ = scene.ray_cast(deps, Vector((x, y0, rz)), Vector((0, dy, 0)), distance=1.2)
                if ok and obj.name != "CONV_Exterior_Cladding_Shell":
                    guard_hits += 1
                    break

    # Fire stairwell ceiling blocks (true shaft centers: Central SW-Core (-4.3, -8.0) & North NE-Core (4.3, 35.4) across all 4 floor transitions!)
    fire_stair_blocks = []
    for label, cx, cy in (("central_fire_stair", -4.3, -8.0), ("north_fire_stair", 4.3, 35.4)):
        for fl_z in (2.5, 6.8, 11.0, 15.2):
            ok, loc, _, idx, obj, _ = scene.ray_cast(deps, Vector((cx, cy, fl_z)), Vector((0, 0, 1)), distance=2.5)
            if ok:
                mname = hit_mat(obj, idx)
                if "Ceiling" in mname or "Carpet" in mname or "Concrete_Floor" in mname:
                    fire_stair_blocks.append({"stair": label, "from_z": fl_z, "hit_z": round(loc.z, 3), "hit_mat": mname})

    return {
        "ext_glazing_panes": ext_panes,
        "blocked_ext_panes": len(blocked_panes),
        "blocked_samples": blocked_panes[:10],
        "sky_leaks": len(sky_leaks),
        "sky_leak_samples": sky_leaks[:10],
        "visible_area_lights": len(visible_lights),
        "mirrored_sign_art_uvs": len(mirrored_uvs),
        "mirrored_samples": mirrored_uvs[:10],
        "flat_2node_materials": len(flat_shaders),
        "forensic_circulation": {
            "feature_stair_treads": len(tread_boxes),
            "feature_stair_lowest_gap_m": lowest_gap_m,
            "feature_stair_ceiling_blocks": len(stair_ceil_blocks),
            "feature_stair_ceiling_block_samples": stair_ceil_blocks[:5],
            "feature_stair_2f_guardrail_hits": guard_hits,
            "fire_stair_ceiling_blocks": len(fire_stair_blocks),
            "fire_stair_block_samples": fire_stair_blocks[:8],
        },
    }


# =============================================================================
# 4. CYCLES METAL GPU RENDER SUITE (34 VIEWS: 11 EXT + 12 INT + 3 CUTAWAYS + 8 PROBES)
# =============================================================================
def setup_cycles_metal(scene, samples=48, res_x=1280, res_y=800):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    gpu_used = False
    for d in prefs.devices:
        if d.type == "METAL":
            d.use = True
            gpu_used = True
        else:
            d.use = False
    scene.cycles.device = "GPU" if gpu_used else "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 10
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.0


def set_sky_sun(scene, elevation_deg=34.0, azimuth_deg=218.0, strength=0.85):
    world = scene.world
    if world is None:
        world = bpy.data.worlds.new("RenderWorld")
        scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength * 0.16
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "SINGLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(elevation_deg)
    sky.sun_rotation = math.radians(azimuth_deg)
    sky.air_density = 1.15
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def point_camera(cam_obj, loc, target, lens=28.0, ortho=False, ortho_scale=100.0):
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 500.0


def render_cutaway_view(scene, cam_obj, out_path: Path, z_cut: float, res_x=1400, res_y=1800, ortho_scale=92.0):
    orig_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    hidden_state = {o.name: o.hide_render for o in orig_objs}
    cut_coll = bpy.data.collections.new("TMP_Cutaway")
    scene.collection.children.link(cut_coll)

    lt_objs = [o for o in bpy.data.objects if o.type == "LIGHT"]
    lt_state = {o.name: o.hide_render for o in lt_objs}
    for lt in lt_objs:
        if lt.matrix_world.translation.z > z_cut + 0.1:
            lt.hide_render = True

    cut_objs = []
    for o in orig_objs:
        if "Roof" in o.name or "Mech" in o.name:
            o.hide_render = True
            continue
        o.hide_render = True
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0), clear_outer=True, clear_inner=False)
        if len(bm.faces) > 0:
            me = bpy.data.meshes.new(f"TMP_{o.name}")
            for m in o.data.materials:
                me.materials.append(m)
            bm.to_mesh(me)
            no = bpy.data.objects.new(f"TMP_{o.name}", me)
            cut_coll.objects.link(no)
            cut_objs.append(no)
        bm.free()

    set_sky_sun(scene, elevation_deg=62.0, azimuth_deg=210.0, strength=0.65)
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.cycles.samples = 40
    scene.view_settings.exposure = 0.25
    point_camera(cam_obj, (0.0, 0.0, z_cut + 65.0), (0.0, 0.0, z_cut - 2.0), ortho=True, ortho_scale=ortho_scale)
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)

    for no in cut_objs:
        me = no.data
        bpy.data.objects.remove(no, do_unlink=True)
        bpy.data.meshes.remove(me, do_unlink=True)
    bpy.data.collections.remove(cut_coll)
    for o in orig_objs:
        o.hide_render = hidden_state[o.name]
    for lt in lt_objs:
        lt.hide_render = lt_state[lt.name]


def main():
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
    scene = bpy.context.scene

    colls = list(scene.collection.children)
    sole_coll = colls[0] if len(colls) == 1 else None
    root = bpy.data.objects.get("AssetRoot_convergence_center")
    all_objs = list(bpy.data.objects)
    mesh_objs = [o for o in all_objs if o.type == "MESH"]
    light_objs = [o for o in all_objs if o.type == "LIGHT"]
    cam_objs = [o for o in all_objs if o.type == "CAMERA"]
    font_objs = [o for o in all_objs if o.type == "FONT"]
    unparented = [o.name for o in all_objs if o != root and o.parent != root]
    massing_blocks = [
        db.name for coll_db in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.collections, bpy.data.images)
        for db in coll_db if "massing" in db.name.lower()
    ]
    preview_objs = [o.name for o in all_objs if "preview" in o.name.lower()]
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None]

    xs, ys, zs = [], [], []
    total_verts = 0
    total_faces = 0
    for o in mesh_objs:
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            xs.append(w.x); ys.append(w.y); zs.append(w.z)

    bounds = {"x": [round(min(xs), 4), round(max(xs), 4)], "y": [round(min(ys), 4), round(max(ys), 4)], "z": [round(min(zs), 4), round(max(zs), 4)]}
    contract = {
        "scene_name": scene.name, "scene_ok": scene.name == "Scene",
        "sole_collection": sole_coll.name if sole_coll else None,
        "sole_collection_ok": sole_coll is not None and sole_coll.name == "Asset_convergence_center",
        "coll_props": {k: (list(sole_coll[k]) if hasattr(sole_coll[k], "to_list") else sole_coll[k]) for k in sole_coll.keys()} if sole_coll else {},
        "root_ok": root is not None and tuple(round(v, 5) for v in root.location) == (0.0, 0.0, 0.0) and tuple(round(v, 5) for v in root.scale) == (1.0, 1.0, 1.0),
        "total_objects": len(all_objs), "mesh_objects": len(mesh_objs), "light_objects": len(light_objs),
        "total_verts": total_verts, "total_faces": total_faces,
        "cameras": len(cam_objs), "fonts": len(font_objs), "libraries": len(bpy.data.libraries),
        "unparented": unparented, "preview_objs": preview_objs, "massing_datablocks": len(massing_blocks),
        "packed_images": len(bpy.data.images) - len(unpacked_imgs), "unpacked_images": unpacked_imgs, "bounds_m": bounds,
    }

    print("[AUDIT] Running SAT (4mm & 6mm)...")
    sat = run_sat_audit(mesh_objs, eps_list=(0.004, 0.006), min_area=0.0020)
    print("[AUDIT] Running mesh integrity...")
    integrity = run_mesh_integrity_audit(mesh_objs)
    print("[AUDIT] Running floating components (>18mm)...")
    floating = run_floating_audit(mesh_objs, thresh=0.018)
    print("[AUDIT] Running glazing, lighting, UVs & forensic vertical circulation...")
    glaz = run_glazing_lighting_and_circulation_audit(scene, mesh_objs, light_objs)

    sha = sha256_file(ASSET_PATH)
    report = {
        "asset_path": str(ASSET_PATH.relative_to(REPO)),
        "asset_bytes": ASSET_PATH.stat().st_size,
        "asset_sha256": sha,
        "contract": contract,
        "sat": sat,
        "integrity": integrity,
        "floating": floating,
        "glazing_lighting_uv": glaz,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "inspection_report.json").write_text(json.dumps(report, indent=2))

    fc = glaz["forensic_circulation"]
    print("=" * 76)
    print(f"ASSET: {ASSET_PATH.name} ({ASSET_PATH.stat().st_size:,} bytes) SHA256={sha[:16]}...")
    print(f"CONTRACT: scene_ok={contract['scene_ok']} coll_ok={contract['sole_collection_ok']} root_ok={contract['root_ok']} "
          f"unparented={len(unparented)} cams={len(cam_objs)} fonts={len(font_objs)} libs={len(bpy.data.libraries)} "
          f"massing={len(massing_blocks)} unpacked={len(unpacked_imgs)}/{len(bpy.data.images)}")
    print(f"BOUNDS: X={bounds['x']} Y={bounds['y']} Z={bounds['z']} | verts={total_verts:,} faces={total_faces:,}")
    print(f"SAT 4mm: diff={sat['4mm']['diff_mat']} cross={sat['4mm']['cross_obj']} same={sat['4mm']['same_obj']}")
    print(f"SAT 6mm: diff={sat['6mm']['diff_mat']} cross={sat['6mm']['cross_obj']} same={sat['6mm']['same_obj']}")
    print(f"INTEGRITY: inverted={integrity['inverted_shells']}/{integrity['total_closed_shells']} "
          f"non_manifold={integrity['non_manifold_edges']} smooth90={integrity['smooth_90deg_faces']}")
    print(f"FLOATING (>18mm): {floating['floating_gt_18mm']}/{floating['total_components']}")
    print(f"GLAZING/LIGHT/UV: blocked_ext={glaz['blocked_ext_panes']}/{glaz['ext_glazing_panes']} "
          f"sky_leaks={glaz['sky_leaks']} vis_lights={glaz['visible_area_lights']}/{len(light_objs)} "
          f"mirrored_uv={glaz['mirrored_sign_art_uvs']} flat_mats={glaz['flat_2node_materials']}")
    print(f"FORENSIC CIRCULATION (F01): treads={fc['feature_stair_treads']} lowest_gap={fc['feature_stair_lowest_gap_m']}m "
          f"ceil_blk={fc['feature_stair_ceiling_blocks']} 2f_guard_hits={fc['feature_stair_2f_guardrail_hits']} "
          f"fire_stair_blk={fc['fire_stair_ceiling_blocks']}")
    print("=" * 76)

    if sat["6mm"].get("top_groups"):
        print("SAT 6mm GROUPS:")
        for g in sat["6mm"]["top_groups"][:20]:
            print(" ", g)
    if floating.get("floating_groups"):
        print("FLOATING (>18mm) GROUPS:")
        for g in floating["floating_groups"][:20]:
            print(" ", g)
    if glaz["blocked_samples"]:
        print("BLOCKED GLAZING:", glaz["blocked_samples"][:8])
    if glaz["mirrored_samples"]:
        print("MIRRORED UVs:", glaz["mirrored_samples"][:8])
    if fc["feature_stair_ceiling_block_samples"]:
        print("STAIR CEIL BLOCKS:", fc["feature_stair_ceiling_block_samples"])
    if fc["fire_stair_block_samples"]:
        print("FIRE STAIR BLOCKS:", fc["fire_stair_block_samples"])

    if AUDIT_ONLY:
        print(f"[AUDIT ONLY] Done in {time.time() - t0:.1f}s.")
        return

    # 5. Render full 34-view Cycles Metal GPU suite (11 ext + 3 ext probes + 12 int + 5 int probes + 3 cutaways)
    EXT_DIR.mkdir(parents=True, exist_ok=True)
    INT_DIR.mkdir(parents=True, exist_ok=True)
    setup_cycles_metal(scene, samples=48, res_x=1280, res_y=800)

    cam_data = bpy.data.cameras.new("RenderCam")
    cam_obj = bpy.data.objects.new("RenderCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    ext_views = [
        ("ext_01_sw_plaza_hero", (-58.0, -72.0, 12.0), (-2.0, -14.0, 9.5), 28.0, (32.0, 215.0, 0.85)),
        ("ext_02_nw_corner_hero", (-56.0, 74.0, 11.5), (-2.0, 16.0, 10.0), 28.0, (28.0, 140.0, 0.85)),
        ("ext_03_south_frontal_plaza", (-2.0, -82.0, 9.0), (0.0, -25.0, 9.5), 32.0, (35.0, 205.0, 0.85)),
        ("ext_04_north_state_st", (0.0, 82.0, 9.0), (0.0, 25.0, 10.0), 32.0, (32.0, 130.0, 0.85)),
        ("ext_05_west_foundry_dr", (-74.0, 2.0, 13.0), (0.0, 0.0, 10.0), 26.0, (34.0, 225.0, 0.85)),
        ("ext_06_east_ne_oblique", (58.0, 68.0, 13.0), (2.0, 10.0, 10.0), 28.0, (36.0, 55.0, 0.85)),
        ("ext_07_east_se_oblique", (58.0, -68.0, 13.0), (2.0, -10.0, 10.0), 28.0, (36.0, 310.0, 0.85)),
        ("ext_08_south_monument_canopy", (-24.0, -64.0, 2.8), (-4.0, -40.0, 3.8), 35.0, (34.0, 210.0, 0.85)),
        ("ext_09_nw_tower_closeup", (-40.0, 60.0, 8.5), (-15.0, 38.0, 10.5), 35.0, (30.0, 140.0, 0.85)),
        ("ext_10_aerial_top_down", (0.0, 0.0, 130.0), (0.0, 0.0, 0.0), 0.0, (55.0, 210.0, 0.80)),
        ("ext_11_high_sw_aerial_iso", (-82.0, -84.0, 56.0), (0.0, 0.0, 8.0), 30.0, (38.0, 215.0, 0.85)),
        # Exact 1:1 re-renders of verifier-2 review_r01 Exterior Probes (F04, F05, F06!)
        ("probe_ext_01_sw_plaza_trees_monument", (-18.0, -56.0, 2.6), (-4.0, -44.0, 3.0), 32.0, (34.0, 210.0, 0.85)),
        ("probe_ext_02_west_connector_veil", (-44.0, -24.5, 9.5), (-15.0, -23.5, 10.5), 34.0, (32.0, 230.0, 0.85)),
        ("probe_ext_03_east_generator_arborvitae", (33.0, 31.0, 3.2), (20.8, 24.8, 1.5), 32.0, (36.0, 60.0, 0.85)),
    ]

    int_views = [
        ("int_01_atrium_lobby_cso", (10.2, -40.6, 2.15), (-1.5, -29.5, 2.75), 20.0, 0.35),
        ("int_02_sw_conference_cso", (-15.5, -40.8, 1.85), (-9.5, -30.5, 1.55), 21.0, 0.35),
        ("int_03_connector_feature_stair", (-1.5, -25.8, 1.95), (9.5, -22.0, 2.35), 22.0, 0.40),
        ("int_04_foundry_cafe_nw", (-14.5, 20.5, 1.85), (-7.5, 34.5, 1.50), 22.0, 0.40),
        ("int_05_carr_1f_coworking", (1.5, 15.2, 1.95), (12.5, 25.5, 1.35), 22.0, 0.40),
        ("int_06_2f_mezzanine_overlook", (-11.5, -29.0, 6.20), (9.5, -36.5, 4.20), 20.0, 0.35),
        ("int_07_2f_carr_offices_kitchen", (-2.5, 40.2, 6.20), (-11.5, 34.0, 5.70), 22.0, 0.40),
        ("int_08_3f_panoramic_boardroom", (-15.8, -39.8, 10.20), (6.0, -34.2, 9.50), 21.0, 0.35),
        ("int_09_elevator_lobby", (-11.5, -17.5, 1.75), (-6.2, -13.2, 1.65), 22.0, 0.45),
        ("int_10_restrooms_vanity_stalls", (4.8, -16.4, 1.65), (-1.2, -16.2, 1.15), 19.0, 0.45),
        ("int_11_fire_stairwell", (-5.7, -9.8, 2.20), (-3.6, -6.4, 2.00), 19.0, 0.50),
        ("int_12_4f_innovation_suites", (-8.2, 2.5, 14.30), (10.5, 22.0, 13.50), 21.0, 0.40),
        # Exact 1:1 re-renders of verifier-2 review_r01 Interior Forensic Probes (F01, F02, F03, F07!)
        ("probe_int_01_connector_stair_open", (1.2, -25.2, 1.65), (9.8, -22.8, 2.30), 22.0, 0.45),
        ("probe_int_02_2f_stair_guardrails", (2.5, -24.5, 6.20), (10.0, -22.5, 4.10), 22.0, 0.45),
        ("probe_int_03_2f_kitchenette_detailed", (-4.5, 39.0, 5.90), (-11.5, 34.5, 5.60), 24.0, 0.45),
        ("probe_int_04_foundry_cafe_clear", (-12.5, 24.5, 1.80), (-8.5, 35.5, 1.60), 26.0, 0.45),
        ("probe_int_05_1f_restroom_doors_ada", (10.5, -15.0, 1.85), (2.5, -15.0, 1.50), 22.0, 0.50),
    ]

    rendered = []
    for name, loc, tgt, lens, (el, az, st_v) in ext_views:
        if ONLY_SET and name not in ONLY_SET:
            continue
        set_sky_sun(scene, elevation_deg=el, azimuth_deg=az, strength=st_v)
        scene.view_settings.exposure = 0.0
        if name == "ext_10_aerial_top_down":
            scene.render.resolution_x, scene.render.resolution_y = 1100, 1400
            point_camera(cam_obj, loc, tgt, ortho=True, ortho_scale=106.0)
        else:
            scene.render.resolution_x, scene.render.resolution_y = 1280, 800
            point_camera(cam_obj, loc, tgt, lens=lens)
        out_p = EXT_DIR / f"{name}.png"
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        rendered.append(str(out_p.relative_to(OUT_DIR)))
        print(f"  [RENDER] {name}.png")

    set_sky_sun(scene, elevation_deg=34.0, azimuth_deg=210.0, strength=0.70)
    scene.render.resolution_x, scene.render.resolution_y = 1280, 800
    scene.cycles.samples = 56
    for name, loc, tgt, lens, exp in int_views:
        if ONLY_SET and name not in ONLY_SET:
            continue
        scene.view_settings.exposure = exp
        point_camera(cam_obj, loc, tgt, lens=lens)
        out_p = INT_DIR / f"{name}.png"
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        rendered.append(str(out_p.relative_to(OUT_DIR)))
        print(f"  [RENDER] {name}.png")

    for name, zc in [
        ("cut_01_floor1_atrium_commons", 3.15),
        ("cut_02_floor2_mezzanine_carr", 7.30),
        ("cut_03_floor4_innovation_suites", 15.20),
    ]:
        if ONLY_SET and name not in ONLY_SET:
            continue
        out_p = INT_DIR / f"{name}.png"
        render_cutaway_view(scene, cam_obj, out_p, zc)
        rendered.append(str(out_p.relative_to(OUT_DIR)))
        print(f"  [RENDER] {name}.png")

    blend_mtime = ASSET_PATH.stat().st_mtime
    stale = [r for r in rendered if (OUT_DIR / r).stat().st_mtime < blend_mtime]
    meta = {
        "building_id": "convergence_center",
        "revision": "revision_r02",
        "asset_path": str(ASSET_PATH.relative_to(REPO)),
        "asset_bytes": ASSET_PATH.stat().st_size,
        "asset_sha256": sha,
        "renders_count": len(rendered),
        "stale_renders": len(stale),
        "renders": rendered,
        "elapsed_sec": round(time.time() - t0, 1),
    }
    (OUT_DIR / "metadata.json").write_text(json.dumps(meta, indent=2))
    print(f"[DONE] Rendered {len(rendered)} views (stale={len(stale)}) in {time.time() - t0:.1f}s.")


if __name__ == "__main__":
    main()
