"""Strict Fresh-Open Reopened Audit for Campus Edge on Pierce (massing_campus_edge_343e3d8).
Matches exact independent reviewer 2D-clipped SAT (<= 6.0 mm, >= 0.004 m2, incl. intra-object)
plus glazing raycast, invisible native lights, packed images, cameras/fonts/strays, and contract check."""
import bpy
import os
import sys
import json
import math
import hashlib
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_campus_edge_343e3d8"
BLEND_REL = f"modular/buildings/{ASSET_ID}.blend"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clip_poly_2d(subject, clip):
    def inside(p, cp1, cp2):
        return (cp2[0] - cp1[0]) * (p[1] - cp1[1]) - (cp2[1] - cp1[1]) * (p[0] - cp1[0]) >= -1e-9

    def intersect(cp1, cp2, s, e):
        dc = (cp1[0] - cp2[0], cp1[1] - cp2[1])
        dp = (s[0] - e[0], s[1] - e[1])
        n1 = cp1[0] * cp2[1] - cp1[1] * cp2[0]
        n2 = s[0] * e[1] - s[1] * e[0]
        denom = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(denom) < 1e-12:
            return e
        return ((n1 * dp[0] - n2 * dc[0]) / denom, (n1 * dp[1] - n2 * dc[1]) / denom)

    out = list(subject)
    cp1 = clip[-1]
    for cp2 in clip:
        inp = out
        out = []
        if not inp:
            return []
        s = inp[-1]
        for e in inp:
            if inside(e, cp1, cp2):
                if not inside(s, cp1, cp2):
                    out.append(intersect(cp1, cp2, s, e))
                out.append(e)
            elif inside(s, cp1, cp2):
                out.append(intersect(cp1, cp2, s, e))
            s = e
        cp1 = cp2
    return out


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return abs(a) * 0.5


def make_basis(n):
    up = Vector((0.0, 0.0, 1.0)) if abs(n.z) < 0.9 else Vector((1.0, 0.0, 0.0))
    u = n.cross(up).normalized()
    v = n.cross(u).normalized()
    return u, v


def ensure_ccw(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return pts if a >= 0 else list(reversed(pts))


def run_sat_coplanar(meshes, max_dist=0.006, min_area=0.004):
    polys = []
    for obj in meshes:
        if obj.hide_render:
            continue
        mw = obj.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = obj.data
        mats = me.materials
        verts = [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            if p.area < min_area * 0.5:
                continue
            n = nm @ p.normal
            if n.length < 1e-8:
                continue
            n.normalize()
            pts = [verts[vi] for vi in p.vertices]
            c = sum(pts, Vector()) / len(pts)
            if abs(n.z) > 0.95 and c.z <= -0.15:
                continue
            xs = [v.x for v in pts]
            ys = [v.y for v in pts]
            zs = [v.z for v in pts]
            mat_name = mats[p.material_index].name if (0 <= p.material_index < len(mats) and mats[p.material_index]) else "<None>"
            polys.append({
                "obj": obj.name,
                "mat": mat_name,
                "n": n,
                "c": c,
                "pts": pts,
                "bb": (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)),
                "area": p.area,
            })

    cell = 1.5
    grid = defaultdict(list)
    for idx, p in enumerate(polys):
        nx = int(round(p["n"].x * 10))
        ny = int(round(p["n"].y * 10))
        nz = int(round(p["n"].z * 10))
        x0, x1, y0, y1, z0, z1 = p["bb"]
        for ix in range(int(math.floor((x0 - max_dist) / cell)), int(math.floor((x1 + max_dist) / cell)) + 1):
            for iy in range(int(math.floor((y0 - max_dist) / cell)), int(math.floor((y1 + max_dist) / cell)) + 1):
                for iz in range(int(math.floor((z0 - max_dist) / cell)), int(math.floor((z1 + max_dist) / cell)) + 1):
                    grid[(nx, ny, nz, ix, iy, iz)].append(idx)

    seen = set()
    diff_hits = []
    same_hits = []
    for bucket in grid.values():
        m = len(bucket)
        if m < 2:
            continue
        for a_i in range(m):
            ia = bucket[a_i]
            pa = polys[ia]
            ba = pa["bb"]
            for b_i in range(a_i + 1, m):
                ib = bucket[b_i]
                pair = (ia, ib) if ia < ib else (ib, ia)
                if pair in seen:
                    continue
                seen.add(pair)
                pb = polys[ib]
                bb = pb["bb"]
                if (ba[1] + max_dist < bb[0] or bb[1] + max_dist < ba[0] or
                    ba[3] + max_dist < bb[2] or bb[3] + max_dist < ba[2] or
                    ba[5] + max_dist < bb[4] or bb[5] + max_dist < ba[4]):
                    continue
                if pa["n"].dot(pb["n"]) < 0.995:
                    continue
                dist = abs((pb["c"] - pa["c"]).dot(pa["n"]))
                if dist > max_dist:
                    continue
                u, v = make_basis(pa["n"])
                o = pa["c"]
                p2a = ensure_ccw([((pt - o).dot(u), (pt - o).dot(v)) for pt in pa["pts"]])
                p2b = ensure_ccw([((pt - o).dot(u), (pt - o).dot(v)) for pt in pb["pts"]])
                inter = clip_poly_2d(p2a, p2b)
                area = poly_area_2d(inter)
                if area >= min_area:
                    rec = {
                        "obj_a": pa["obj"],
                        "mat_a": pa["mat"],
                        "obj_b": pb["obj"],
                        "mat_b": pb["mat"],
                        "dist_mm": round(dist * 1000.0, 3),
                        "area_m2": round(area, 5),
                        "center": [round(pa["c"].x, 3), round(pa["c"].y, 3), round(pa["c"].z, 3)],
                    }
                    if pa["mat"] != pb["mat"]:
                        diff_hits.append(rec)
                    else:
                        same_hits.append(rec)
    diff_hits.sort(key=lambda r: -r["area_m2"])
    same_hits.sort(key=lambda r: -r["area_m2"])
    return len(polys), diff_hits, same_hits


def run_glazing_raycast(meshes, probe_dist=0.45):
    glass_kw = ("glass", "glazing", "window_pane", "acrylic", "mirror", "water")
    solid_verts, solid_tris, solid_mats = [], [], []
    v_off = 0
    glass_faces = []
    for obj in meshes:
        if obj.hide_render:
            continue
        mw = obj.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = obj.data
        mats = me.materials
        wverts = [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            mat_name = mats[p.material_index].name if (0 <= p.material_index < len(mats) and mats[p.material_index]) else ""
            low = mat_name.lower()
            is_glass = any(k in low for k in glass_kw)
            if is_glass and "glass" in low and "balcony" not in low and "railing" not in low and "shower" not in low and "guard" not in low and "partition" not in low and "interior" not in low:
                n = (nm @ p.normal).normalized()
                if abs(n.z) < 0.35 and p.area > 0.15:
                    pts = [wverts[vi] for vi in p.vertices]
                    c = sum(pts, Vector()) / len(pts)
                    glass_faces.append((obj.name, mat_name, n, c, pts, p.area))
            elif not is_glass:
                vs = [wverts[vi] for vi in p.vertices]
                for vi in range(1, len(vs) - 1):
                    solid_verts.extend([vs[0], vs[vi], vs[vi + 1]])
                    solid_tris.append((v_off, v_off + 1, v_off + 2))
                    solid_mats.append((obj.name, mat_name))
                    v_off += 3
    bvh = BVHTree.FromPolygons(solid_verts, solid_tris, all_triangles=True)
    blocked = []
    for oname, mname, n, c, pts, area in glass_faces:
        u, v = make_basis(n)
        us = [(pt - c).dot(u) for pt in pts]
        vs = [(pt - c).dot(v) for pt in pts]
        du = (max(us) - min(us)) * 0.28
        dv = (max(vs) - min(vs)) * 0.28
        sample_pts = [c, c + u * du + v * dv, c - u * du + v * dv, c + u * du - v * dv, c - u * du - v * dv]
        bp, bm = 0, 0
        ex = None
        for sp in sample_pts:
            h1 = bvh.ray_cast(sp + n * 0.03, n, probe_dist)
            if h1[0] is not None:
                bp += 1
                ex = solid_mats[h1[2]]
            h2 = bvh.ray_cast(sp - n * 0.03, -n, probe_dist)
            if h2[0] is not None:
                bm += 1
                if ex is None:
                    ex = solid_mats[h2[2]]
        if bp >= 3 and bm >= 3:
            blocked.append({"obj": oname, "mat": mname, "center": [round(c.x, 2), round(c.y, 2), round(c.z, 2)], "area": round(area, 2), "blocker": list(ex) if ex else None})
    return len(glass_faces), blocked


def main():
    out_json = f"audit/{ASSET_ID}/second_pass/revision_r02/fresh_open_check.json"
    if "--out" in sys.argv:
        out_json = sys.argv[sys.argv.index("--out") + 1]
    os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=BLEND_REL)
    sc = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")
    meshes = [o for o in col.all_objects if o.type == 'MESH'] if col else []
    lights = [o for o in col.all_objects if o.type == 'LIGHT'] if col else []
    cams = [o for o in bpy.data.objects if o.type == 'CAMERA']
    fonts = [o for o in bpy.data.objects if o.type == 'FONT']
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]
    strays = [o.name for o in bpy.data.objects if (col is None or o.name not in col.all_objects)]
    imgs = list(bpy.data.images)
    unpacked = [im.name for im in imgs if im.packed_file is None]

    # World bbox
    bmin = Vector((1e9, 1e9, 1e9))
    bmax = Vector((-1e9, -1e9, -1e9))
    for o in meshes:
        for c in o.bound_box:
            wc = o.matrix_world @ Vector(c)
            for k in range(3):
                bmin[k] = min(bmin[k], wc[k])
                bmax[k] = max(bmax[k], wc[k])

    n_polys, diff_hits, same_hits = run_sat_coplanar(meshes)
    n_glass, blocked_glass = run_glazing_raycast(meshes)

    res = {
        "asset_id": ASSET_ID,
        "blend_path": BLEND_REL,
        "blend_size_bytes": os.path.getsize(BLEND_REL),
        "blend_sha256": sha256_file(BLEND_REL),
        "scene_name": sc.name,
        "collection_ok": col is not None,
        "root_ok": root is not None and tuple(round(x, 4) for x in root.location) == (0.0, 0.0, 0.0),
        "mesh_count": len(meshes),
        "total_verts": sum(len(o.data.vertices) for o in meshes),
        "total_faces": sum(len(o.data.polygons) for o in meshes),
        "light_count": len(lights),
        "bad_lights": bad_lights,
        "camera_count": len(cams),
        "font_count": len(fonts),
        "stray_objects": strays,
        "materials_count": len(bpy.data.materials),
        "images_count": len(imgs),
        "unpacked_images": unpacked,
        "world_bbox_min": [round(x, 3) for x in bmin],
        "world_bbox_max": [round(x, 3) for x in bmax],
        "sat_checked_polys": n_polys,
        "sat_diff_mat_count": len(diff_hits),
        "sat_same_mat_count": len(same_hits),
        "sat_diff_top10": diff_hits[:10],
        "sat_same_top10": same_hits[:10],
        "glazing_checked": n_glass,
        "glazing_blocked_count": len(blocked_glass),
        "glazing_blocked_top10": blocked_glass[:10],
        "PASS_ALL": (
            col is not None and root is not None
            and len(bad_lights) == 0 and len(cams) == 0 and len(fonts) == 0
            and len(strays) == 0 and len(unpacked) == 0
            and len(diff_hits) == 0 and len(same_hits) == 0 and len(blocked_glass) == 0
        ),
    }
    with open(out_json, "w") as f:
        json.dump(res, f, indent=2)
    print(json.dumps({k: v for k, v in res.items() if not k.endswith("top10")}, indent=2))
    if diff_hits:
        from collections import Counter
        print("DIFF SAT SUMMARY:", Counter((r["obj_a"], r["mat_a"], r["obj_b"], r["mat_b"]) for r in diff_hits).most_common(15))
        print("DIFF SAT TOP10:", diff_hits[:10])
    if same_hits:
        print("SAME SAT:", same_hits[:30])
    if blocked_glass:
        print("BLOCKED GLASS:", blocked_glass[:10])


if __name__ == "__main__":
    main()
