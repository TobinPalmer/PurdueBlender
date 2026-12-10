"""Independent 16-gate fresh-open technical audit for Rank 104: Alpha Tau Omega (Maltese Manor, FID 785)."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = Path(__file__).resolve().parents[3]
ASSET_ID = "massing_house_301840870_c45a5f4"
BLEND_PATH = REPO / f"modular/buildings/{ASSET_ID}.blend"
MANIFEST_PATH = REPO / "modular/manifest.json"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"


def _poly_area_2d(pts: list[tuple[float, float]]) -> float:
    n = len(pts)
    if n < 3:
        return 0.0
    return 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)))


def _clip_poly(subject: list[tuple[float, float]], clip: list[tuple[float, float]]) -> list[tuple[float, float]]:
    if len(subject) < 3 or len(clip) < 3:
        return []
    # Ensure CCW clip polygon
    area_c = sum(clip[i][0] * clip[(i + 1) % len(clip)][1] - clip[(i + 1) % len(clip)][0] * clip[i][1] for i in range(len(clip)))
    clip_ccw = list(clip) if area_c > 0 else list(reversed(clip))
    out = list(subject)
    for i in range(len(clip_ccw)):
        a = clip_ccw[i]
        b = clip_ccw[(i + 1) % len(clip_ccw)]
        inp = out
        out = []
        if not inp:
            break

        def inside(p: tuple[float, float]) -> bool:
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-7

        def intersect(p1: tuple[float, float], p2: tuple[float, float]) -> tuple[float, float]:
            dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
            dx2, dy2 = b[0] - a[0], b[1] - a[1]
            den = dx1 * dy2 - dy1 * dx2
            if abs(den) < 1e-12:
                return p2
            t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / den
            return (p1[0] + t * dx1, p1[1] + t * dy1)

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


def check_sat(mesh_objs: list[bpy.types.Object]) -> dict:
    buckets: dict[tuple[int, int, int, int], list[dict]] = defaultdict(list)
    ref_orig = Vector((-425.2839, 65.0183, 0.0))
    for ob in mesh_objs:
        if "Foliage" in ob.name:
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
            nk = -n if (n.x, n.y, n.z) < (-n.x, -n.y, -n.z) else n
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
                    (intra if a["obj"] == b["obj"] else inter).append(rec)
    return {"sat_inter_count": len(inter), "sat_intra_count": len(intra), "inter_samples": inter[:10], "intra_samples": intra[:10]}


def check_glazing(glass_ob: bpy.types.Object, blocker_objs: list[bpy.types.Object]) -> dict:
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


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    args = ap.parse_args(argv)

    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    sha256 = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
    size_mb = round(BLEND_PATH.stat().st_size / (1024 * 1024), 3)

    scene = bpy.context.scene
    coll = bpy.data.collections.get(COLL_NAME)
    root = bpy.data.objects.get(ROOT_NAME)
    objs = sorted(o.name for o in bpy.data.objects)
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    light_objs = [o for o in bpy.data.objects if o.type == "LIGHT"]

    # Shell bounds & full asset bounds in campus WORLD meters
    shell_ob = bpy.data.objects.get("ATO_Exterior_Shell")
    s_pts = [shell_ob.matrix_world @ v.co for v in shell_ob.data.vertices] if shell_ob else []
    shell_bounds = {
        "x": [round(min(p.x for p in s_pts), 3), round(max(p.x for p in s_pts), 3)],
        "y": [round(min(p.y for p in s_pts), 3), round(max(p.y for p in s_pts), 3)],
        "z": [round(min(p.z for p in s_pts), 3), round(max(p.z for p in s_pts), 3)],
    }
    all_pts = [o.matrix_world @ v.co for o in mesh_objs for v in o.data.vertices]
    full_xy = [round(min(p.x for p in all_pts), 3), round(max(p.x for p in all_pts), 3), round(min(p.y for p in all_pts), 3), round(max(p.y for p in all_pts), 3)]

    # Manifest neighbor collision audit (excluding campus_site & self!)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    collisions = []
    for a in manifest.get("assets", []):
        if a["id"] in (ASSET_ID, "campus_site"):
            continue
        bw = a.get("bounds_world_m") or a.get("source_bounds_world_m")
        if not bw:
            continue
        bx0, bx1 = bw[0]
        by0, by1 = bw[1]
        if not (full_xy[1] < bx0 or full_xy[0] > bx1 or full_xy[3] < by0 or full_xy[2] > by1):
            collisions.append({"id": a["id"], "bounds_xy": [round(bx0, 2), round(bx1, 2), round(by0, 2), round(by1, 2)]})

    imgs = list(bpy.data.images)
    imgs_packed = [im for im in imgs if im.packed_file is not None]
    bad_lights = [o.name for o in light_objs if (o.visible_camera or o.visible_glossy or o.visible_transmission)]
    leaked_cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    leaked_fonts = [o.name for o in bpy.data.objects if o.type == "FONT"]
    ext_libs = [l.filepath for l in bpy.data.libraries]
    stray = [o.name for o in bpy.data.objects if coll is None or o.name not in coll.objects or (o != root and o.parent != root)]
    nan_verts = sum(1 for o in mesh_objs for v in o.data.vertices if any(math.isnan(c) or math.isinf(c) for c in v.co))

    glass_ob = bpy.data.objects.get("ATO_Exterior_Glass")
    blockers = [o for o in mesh_objs if o != glass_ob and "Foliage" not in o.name and "Site_Ground" not in o.name]
    glazing = check_glazing(glass_ob, blockers) if glass_ob else {"panes": 0, "blocked": 999, "details": []}
    sat = check_sat(mesh_objs)

    checks = {
        "scene_name_ok": scene.name == SCENE_NAME,
        "collection_ok": coll is not None and len(bpy.data.collections) == 1,
        "root_at_origin": root is not None and max(abs(c) for c in root.location) < 1e-4,
        "shell_bounds_world_ok": (-439.5 <= shell_bounds["x"][0] <= -435.5) and (-414.5 <= shell_bounds["x"][1] <= -412.5) and (45.0 <= shell_bounds["y"][0] <= 47.0) and (83.0 <= shell_bounds["y"][1] <= 86.0),
        "height_lidar_ok": 14.8 <= shell_bounds["z"][1] <= 15.6,
        "zero_neighbor_collisions": len(collisions) == 0,
        "all_images_packed": len(imgs) >= 18 and len(imgs_packed) == len(imgs),
        "all_lights_invisible": len(light_objs) >= 16 and len(bad_lights) == 0,
        "zero_leaked_cameras": len(leaked_cams) == 0,
        "zero_leaked_fonts": len(leaked_fonts) == 0,
        "zero_external_libraries": len(ext_libs) == 0,
        "zero_stray_objects": len(stray) == 0,
        "zero_nan_verts": nan_verts == 0,
        "glazing_zero_blocked": glazing["panes"] > 50 and glazing["blocked"] == 0,
        "sat_zero_inter": sat["sat_inter_count"] == 0,
        "sat_zero_intra": sat["sat_intra_count"] == 0,
    }
    report = {
        "asset_id": ASSET_ID,
        "revision": args.rev,
        "blend_sha256": sha256,
        "blend_size_mb": size_mb,
        "objects": objs,
        "shell_bounds_world": shell_bounds,
        "full_asset_xy_world": full_xy,
        "neighbor_collisions": collisions,
        "images_count": len(imgs),
        "images_packed": len(imgs_packed),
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
        "PASS_ALL": all(checks.values()),
    }
    out_dir = REPO / f"audit/{ASSET_ID}/second_pass/{args.rev}"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "fresh_open_check.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["PASS_ALL"] else 2)


if __name__ == "__main__":
    main()
