"""16-Gate Fresh-Open Technical Audit for Rank 231: Horizon Bank (exact 2D polygon SAT + bi-directional glazing raycast)."""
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
ASSET_ID = "massing_horizon_bank_debc8f2"
BLEND_PATH = REPO / f"modular/buildings/{ASSET_ID}.blend"


def _clip_poly_2d(subject: list[tuple[float, float]], clip: list[tuple[float, float]]) -> list[tuple[float, float]]:
    out = list(subject)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        if not out:
            return []
        inp = out
        out = []
        ex, ey = b[0] - a[0], b[1] - a[1]

        def inside(p: tuple[float, float]) -> bool:
            return ex * (p[1] - a[1]) - ey * (p[0] - a[0]) >= -1e-9

        def intersect(p1: tuple[float, float], p2: tuple[float, float]) -> tuple[float, float]:
            d1 = ex * (p1[1] - a[1]) - ey * (p1[0] - a[0])
            d2 = ex * (p2[1] - a[1]) - ey * (p2[0] - a[0])
            t = d1 / (d1 - d2 + 1e-18)
            return (p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1]))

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


def _poly_area_2d(pts: list[tuple[float, float]]) -> float:
    if len(pts) < 3:
        return 0.0
    return 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))))


def _ensure_ccw_2d(pts: list[tuple[float, float]]) -> list[tuple[float, float]]:
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if a >= 0 else list(reversed(pts))


def check_sat_coplanar(mesh_objs: list[bpy.types.Object]) -> dict:
    """Exact 2D Sutherland-Hodgman polygon SAT intersection across truly coplanar same-normal faces (excl. organic foliage)."""
    # Anchor plane distances near building center so large WORLD coords (Y~2260 m) never suffer float32 normal*coord drift!
    ref_orig = Vector((-732.8585, 2257.1061, 0.0))
    buckets: dict[tuple[int, int, int, int], list[tuple[str, int, Vector, Vector, list[tuple[float, float]], tuple[float, float, float, float]]]] = defaultdict(list)
    for ob in mesh_objs:
        if "Foliage" in ob.name:
            continue
        mw = ob.matrix_world
        nm = mw.to_3x3()
        me = ob.data
        verts = [(mw @ v.co) - ref_orig for v in me.vertices]
        for fi, poly in enumerate(me.polygons):
            n = (nm @ poly.normal).normalized()
            if n.length < 0.5:
                continue
            c = (mw @ poly.center) - ref_orig
            d = n.dot(c)
            key = (int(round(n.x * 100)), int(round(n.y * 100)), int(round(n.z * 100)), int(round(d * 200)))
            ref = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
            t1 = n.cross(ref).normalized()
            t2 = n.cross(t1).normalized()
            pts2 = _ensure_ccw_2d([(verts[vi].dot(t1), verts[vi].dot(t2)) for vi in poly.vertices])
            if _poly_area_2d(pts2) < 1e-4:
                continue
            xs = [p[0] for p in pts2]
            ys = [p[1] for p in pts2]
            buckets[key].append((ob.name, fi, n, c, pts2, (min(xs), max(xs), min(ys), max(ys))))

    inter, intra = [], []
    for key, faces in buckets.items():
        if len(faces) < 2:
            continue
        for i in range(len(faces)):
            o1, f1, n1, c1, p1, b1 = faces[i]
            for j in range(i + 1, len(faces)):
                o2, f2, n2, c2, p2, b2 = faces[j]
                if n1.dot(n2) < 0.995:
                    continue
                if abs(n1.dot(c2 - c1)) > 0.004 or abs(n2.dot(c1 - c2)) > 0.004:
                    continue
                if b1[1] <= b2[0] + 1e-3 or b2[1] <= b1[0] + 1e-3 or b1[3] <= b2[2] + 1e-3 or b2[3] <= b1[2] + 1e-3:
                    continue
                clip = _clip_poly_2d(p1, p2)
                area = _poly_area_2d(clip)
                if area > 0.0025:
                    rec = {"a": f"{o1}:{f1}", "b": f"{o2}:{f2}", "area_m2": round(area, 4)}
                    if o1 == o2:
                        intra.append(rec)
                    else:
                        inter.append(rec)
    return {"sat_inter_count": len(inter), "sat_intra_count": len(intra), "inter_samples": inter[:10], "intra_samples": intra[:10]}


def check_glazing(glass_obj: bpy.types.Object, opaque_objs: list[bpy.types.Object]) -> dict:
    """Bi-directional outward & inward BVH raycast verifying 0 blocked exterior glazing panes."""
    bvhs = []
    for ob in opaque_objs:
        if "Foliage" in ob.name or "Site" in ob.name:
            continue
        mw = ob.matrix_world
        verts = [mw @ v.co for v in ob.data.vertices]
        polys = [tuple(p.vertices) for p in ob.data.polygons]
        if verts and polys:
            bvhs.append((ob.name, BVHTree.FromPolygons(verts, polys)))

    mw = glass_obj.matrix_world
    nm = mw.to_3x3()
    blocked = []
    panes = len(glass_obj.data.polygons)
    for fi, poly in enumerate(glass_obj.data.polygons):
        c = mw @ poly.center
        n = (nm @ poly.normal).normalized()
        for label, d_vec in (("out", n), ("in", -n)):
            orig = c + d_vec * 0.03
            for oname, bvh in bvhs:
                hit, _, _, dist = bvh.ray_cast(orig, d_vec, 0.35)
                if hit is not None:
                    blocked.append({"pane": fi, "dir": label, "hit_obj": oname, "dist_m": round(dist, 4)})
                    break
    return {"panes": panes, "blocked": len(blocked), "details": blocked[:12]}


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    args = ap.parse_args(argv)

    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    coll = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")
    objs = sorted(coll.objects, key=lambda o: o.name) if coll else []
    meshes = [o for o in objs if o.type == "MESH"]
    lights = [o for o in objs if o.type == "LIGHT"]

    shell = bpy.data.objects.get("HB_Exterior_Shell")
    xs, ys, zs = [], [], []
    if shell:
        mw = shell.matrix_world
        for v in shell.data.vertices:
            p = mw @ v.co
            xs.append(p.x); ys.append(p.y); zs.append(p.z)

    nan_verts = sum(1 for o in meshes for v in o.data.vertices if any(math.isnan(c) or math.isinf(c) for c in v.co))
    imgs = list(bpy.data.images)
    packed = sum(1 for im in imgs if im.packed_file is not None)
    bad_cam_lights = sum(1 for l in lights if getattr(l, "visible_camera", True))
    bad_glossy_lights = sum(1 for l in lights if getattr(l, "visible_glossy", True))
    leaked_cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    leaked_fonts = [o.name for o in bpy.data.objects if o.type == "FONT"]
    ext_libs = [lib.filepath for lib in bpy.data.libraries]
    stray_objs = [o.name for o in bpy.data.objects if coll is None or o.name not in coll.objects]

    glass = bpy.data.objects.get("HB_Exterior_Glass")
    glazing = check_glazing(glass, [o for o in meshes if o != glass]) if glass else {"panes": 0, "blocked": 999, "details": []}
    sat = check_sat_coplanar(meshes)

    sha = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
    checks = {
        "scene_name_ok": scene.name == f"Building_{ASSET_ID}",
        "collection_ok": coll is not None,
        "root_at_origin": root is not None and root.location.length < 1e-4,
        "shell_bounds_world_ok": bool(xs) and (-746.0 <= min(xs) <= -743.5) and (-722.0 <= max(xs) <= -720.5) and (2244.5 <= min(ys) <= 2246.5) and (2267.5 <= max(ys) <= 2270.0),
        "height_lidar_ok": bool(zs) and (6.45 <= max(zs) <= 7.25),
        "all_images_packed": len(imgs) >= 16 and packed == len(imgs),
        "all_lights_camera_invisible": len(lights) > 0 and bad_cam_lights == 0,
        "all_lights_glossy_invisible": len(lights) > 0 and bad_glossy_lights == 0,
        "zero_leaked_cameras": len(leaked_cams) == 0,
        "zero_leaked_fonts": len(leaked_fonts) == 0,
        "zero_external_libraries": len(ext_libs) == 0,
        "zero_stray_objects": len(stray_objs) == 0,
        "zero_nan_verts": nan_verts == 0,
        "glazing_zero_blocked": glazing["panes"] >= 20 and glazing["blocked"] == 0,
        "sat_zero_inter": sat["sat_inter_count"] == 0,
        "sat_zero_intra": sat["sat_intra_count"] == 0,
    }
    report = {
        "asset_id": ASSET_ID,
        "revision": args.rev,
        "blend_sha256": sha,
        "blend_size_mb": round(os.path.getsize(BLEND_PATH) / (1024 * 1024), 3),
        "objects": [o.name for o in objs],
        "shell_bounds_world": {"x": [round(min(xs), 3), round(max(xs), 3)], "y": [round(min(ys), 3), round(max(ys), 3)], "z": [round(min(zs), 3), round(max(zs), 3)]} if xs else {},
        "images_count": len(imgs),
        "images_packed": packed,
        "lights_count": len(lights),
        "visible_glossy_lights": bad_glossy_lights,
        "leaked_cameras": leaked_cams,
        "leaked_fonts": leaked_fonts,
        "external_libraries": ext_libs,
        "stray_objects": stray_objs,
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
    if not report["PASS_ALL"]:
        sys.exit(2)


if __name__ == "__main__":
    main()
