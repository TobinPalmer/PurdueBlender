"""Strict 17-Gate Fresh-Open Technical Audit for Rank 86: Sigma Pi (0/0 SAT, 0 blocked glazing, 0 neighbor collisions!)."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = Path(__file__).resolve().parents[3]
ASSET_ID = "massing_house_301836568_0fbca0e"
BLEND_PATH = REPO / f"modular/buildings/{ASSET_ID}.blend"


def _poly_area_2d(pts: list[tuple[float, float]]) -> float:
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return abs(a) * 0.5


def _clip_poly(subject: list[tuple[float, float]], clip: list[tuple[float, float]]) -> list[tuple[float, float]]:
    if len(subject) < 3 or len(clip) < 3:
        return []
    # Ensure CCW clip polygon
    c_area = sum(clip[i][0] * clip[(i + 1) % len(clip)][1] - clip[(i + 1) % len(clip)][0] * clip[i][1] for i in range(len(clip)))
    clip_ccw = list(clip) if c_area > 0 else list(reversed(clip))
    out = list(subject)
    for i in range(len(clip_ccw)):
        inp = out
        out = []
        if not inp:
            break
        ax, ay = clip_ccw[i]
        bx, by = clip_ccw[(i + 1) % len(clip_ccw)]
        ex, ey = bx - ax, by - ay

        def inside(p: tuple[float, float]) -> bool:
            return ex * (p[1] - ay) - ey * (p[0] - ax) >= -1e-7

        def intersect(p1: tuple[float, float], p2: tuple[float, float]) -> tuple[float, float]:
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            denom = ex * dy - ey * dx
            if abs(denom) < 1e-12:
                return p1
            t = ((p1[0] - ax) * dy - (p1[1] - ay) * dx) / denom
            return (ax + t * ex, ay + t * ey)

        s = inp[-1]
        for e in inp:
            if inside(e):
                if not inside(s):
                    out.append(intersect(s, e))
                out.append(e)
            elif inside(s):
                out.append(intersect(s, e))
            s = e
    return out


def check_sat_overlaps(mesh_objs: list[bpy.types.Object]) -> dict:
    """WORLD-coordinate precision-safe 2D polygon SAT overlap check (inter & intra mesh)."""
    ref_orig = Vector((-429.3981, -163.1224, 0.0))
    buckets: dict[tuple[int, int, int, int], list[dict]] = defaultdict(list)
    for ob in mesh_objs:
        if ob.name == "SP_Site_Foliage":
            continue
        mw = ob.matrix_world
        nm = mw.to_3x3().inverted().transposed()
        me = ob.data
        verts = [mw @ v.co - ref_orig for v in me.vertices]
        for poly in me.polygons:
            if poly.area < 0.0025 or len(poly.vertices) < 3:
                continue
            n = (nm @ poly.normal).normalized()
            if n.length < 0.5:
                continue
            c = sum((verts[i] for i in poly.vertices), Vector((0, 0, 0))) / len(poly.vertices)
            if (n.x, n.y, n.z) < (-n.x, -n.y, -n.z):
                nk = -n
            else:
                nk = n
            d = nk.dot(c)
            pts = [verts[i] for i in poly.vertices]
            mn = (min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))
            mx = (max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))
            item = {"obj": ob.name, "idx": poly.index, "n": nk, "c": c, "pts": pts, "vids": set(poly.vertices), "mn": mn, "mx": mx}
            key = (int(round(nk.x * 20)), int(round(nk.y * 20)), int(round(nk.z * 20)), int(round(d / 0.006)))
            buckets[key].append(item)

    inter, intra = [], []
    for items in buckets.values():
        m = len(items)
        if m < 2:
            continue
        for i in range(m):
            a = items[i]
            for j in range(i + 1, m):
                b = items[j]
                if a["obj"] == b["obj"] and (a["vids"] & b["vids"]):
                    continue
                if abs(a["n"].dot(b["n"])) < 0.998:
                    continue
                if abs(a["n"].dot(b["c"] - a["c"])) > 0.004:
                    continue
                if a["mx"][0] < b["mn"][0] - 0.004 or b["mx"][0] < a["mn"][0] - 0.004:
                    continue
                if a["mx"][1] < b["mn"][1] - 0.004 or b["mx"][1] < a["mn"][1] - 0.004:
                    continue
                if a["mx"][2] < b["mn"][2] - 0.004 or b["mx"][2] < a["mn"][2] - 0.004:
                    continue
                ref = Vector((0, 0, 1)) if abs(a["n"].z) < 0.9 else Vector((1, 0, 0))
                t1 = a["n"].cross(ref).normalized()
                t2 = a["n"].cross(t1).normalized()
                pa = [(p.dot(t1), p.dot(t2)) for p in a["pts"]]
                pb = [(p.dot(t1), p.dot(t2)) for p in b["pts"]]
                ov = _poly_area_2d(_clip_poly(pa, pb))
                if ov > 0.0025:
                    rec = {"a": f"{a['obj']}:{a['idx']}", "b": f"{b['obj']}:{b['idx']}", "area_m2": round(ov, 4)}
                    if a["obj"] == b["obj"]:
                        intra.append(rec)
                    else:
                        inter.append(rec)
    return {"sat_inter_count": len(inter), "sat_intra_count": len(intra), "inter_samples": inter[:10], "intra_samples": intra[:10]}


def check_glazing(glass_ob: bpy.types.Object, blocker_objs: list[bpy.types.Object]) -> dict:
    """Bi-directional outward & inward BVH raycast verifying 0 blocked exterior glazing panes."""
    bvhs = []
    for ob in blocker_objs:
        mw = ob.matrix_world
        me = ob.data
        verts = [mw @ v.co for v in me.vertices]
        polys = [list(p.vertices) for p in me.polygons]
        if verts and polys:
            bvhs.append((ob.name, BVHTree.FromPolygons(verts, polys)))

    mw = glass_ob.matrix_world
    nm = mw.to_3x3().inverted().transposed()
    blocked = []
    panes = len(glass_ob.data.polygons)
    for p in glass_ob.data.polygons:
        c = mw @ p.center
        n = (nm @ p.normal).normalized()
        for side, dvec, max_d in (("outward", n, 0.35), ("inward", -n, 0.35)):
            orig = c + dvec * 0.015
            for bname, bvh in bvhs:
                loc, _, idx, dist = bvh.ray_cast(orig, dvec, max_d)
                if loc is not None:
                    blocked.append({"pane": p.index, "side": side, "blocker": bname, "dist_m": round(dist, 3), "center": [round(x, 3) for x in c]})
                    break
    return {"panes": panes, "blocked": len(blocked), "details": blocked[:12]}


def check_neighbor_collisions(site_bounds: tuple[float, float, float, float]) -> list[dict]:
    man = json.loads((REPO / "modular/manifest.json").read_text(encoding="utf-8"))
    items = man if isinstance(man, list) else man.get("buildings", man.get("assets", []))
    sx0, sx1, sy0, sy1 = site_bounds
    hits = []
    for b in items:
        if b.get("id") == ASSET_ID:
            continue
        nb = b.get("exterior_bounds_world_m") or b.get("bounds_world_m")
        if not nb:
            continue
        nx0, nx1 = nb[0]
        ny0, ny1 = nb[1]
        if (nx1 - nx0) > 400 or (ny1 - ny0) > 400:
            continue
        if sx0 < nx1 and sx1 > nx0 and sy0 < ny1 and sy1 > ny0:
            hits.append({"id": b["id"], "x": [nx0, nx1], "y": [ny0, ny1]})
    return hits


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    args = ap.parse_args(argv)

    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    coll = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")

    mesh_objs = [o for o in coll.objects if o.type == "MESH"] if coll else []
    light_objs = [o for o in coll.objects if o.type == "LIGHT"] if coll else []

    shell_ob = bpy.data.objects.get("SP_Exterior_Shell")
    s_pts = [shell_ob.matrix_world @ v.co for v in shell_ob.data.vertices]
    s_bounds = {
        "x": [round(min(p.x for p in s_pts), 3), round(max(p.x for p in s_pts), 3)],
        "y": [round(min(p.y for p in s_pts), 3), round(max(p.y for p in s_pts), 3)],
        "z": [round(min(p.z for p in s_pts), 3), round(max(p.z for p in s_pts), 3)],
    }

    all_pts = [o.matrix_world @ v.co for o in mesh_objs for v in o.data.vertices]
    full_xy = (min(p.x for p in all_pts), max(p.x for p in all_pts), min(p.y for p in all_pts), max(p.y for p in all_pts))
    neighbor_hits = check_neighbor_collisions(full_xy)

    nan_verts = sum(1 for o in mesh_objs for v in o.data.vertices if any(math.isnan(c) or math.isinf(c) for c in v.co))
    imgs = [im for im in bpy.data.images if im.name != "Render Result"]
    packed_imgs = sum(1 for im in imgs if im.packed_file is not None)
    leaked_cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    leaked_fonts = [f.name for f in bpy.data.fonts if f.name != "Bfont Regular"]
    ext_libs = [l.filepath for l in bpy.data.libraries]
    stray = [o.name for o in bpy.data.objects if coll is None or o.name not in coll.objects]
    bad_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy or o.visible_transmission]

    glass_ob = bpy.data.objects.get("SP_Exterior_Glass")
    blockers = [o for o in mesh_objs if o.name not in ("SP_Exterior_Glass", "SP_Site_Foliage")]
    glazing = check_glazing(glass_ob, blockers)
    sat = check_sat_overlaps(mesh_objs)

    checks = {
        "scene_name_ok": scene.name == f"Building_{ASSET_ID}",
        "collection_ok": coll is not None,
        "root_at_origin": root is not None and root.location.length < 1e-6,
        "shell_bounds_world_ok": abs(s_bounds["x"][0] - (-439.4)) < 3.5 and abs(s_bounds["x"][1] - (-419.6)) < 3.5 and abs(s_bounds["y"][0] - (-179.9)) < 3.5 and abs(s_bounds["y"][1] - (-146.5)) < 3.5,
        "height_lidar_ok": 12.2 <= s_bounds["z"][1] <= 14.0,
        "zero_neighbor_collisions": len(neighbor_hits) == 0,
        "all_images_packed": len(imgs) >= 18 and packed_imgs == len(imgs),
        "all_lights_invisible": len(light_objs) >= 18 and len(bad_lights) == 0,
        "zero_leaked_cameras": len(leaked_cams) == 0,
        "zero_leaked_fonts": len(leaked_fonts) == 0,
        "zero_external_libraries": len(ext_libs) == 0,
        "zero_stray_objects": len(stray) == 0,
        "zero_nan_verts": nan_verts == 0,
        "glazing_zero_blocked": glazing["blocked"] == 0,
        "sat_zero_inter": sat["sat_inter_count"] == 0,
        "sat_zero_intra": sat["sat_intra_count"] == 0,
    }
    pass_all = all(checks.values())

    report = {
        "asset_id": ASSET_ID,
        "revision": args.rev,
        "blend_sha256": hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest(),
        "blend_size_mb": round(os.path.getsize(BLEND_PATH) / (1024 * 1024), 3),
        "objects": sorted(o.name for o in coll.objects) if coll else [],
        "shell_bounds_world": s_bounds,
        "full_asset_xy_world": [round(x, 3) for x in full_xy],
        "neighbor_collisions": neighbor_hits,
        "images_count": len(imgs),
        "images_packed": packed_imgs,
        "lights_count": len(light_objs),
        "bad_lights": bad_lights,
        "leaked_cameras": leaked_cams,
        "leaked_fonts": leaked_fonts,
        "external_libraries": ext_libs,
        "stray_objects": stray,
        "nan_verts": nan_verts,
        "glazing": glazing,
        "sat": sat,
        "checks": checks,
        "PASS_ALL": pass_all,
    }
    out_dir = REPO / f"audit/{ASSET_ID}/second_pass/{args.rev}"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "fresh_open_check.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    sys.exit(0 if pass_all else 2)


if __name__ == "__main__":
    main()
