"""Strict post-save fresh-open technical audit for Rank 219 Schowe House (full 3D SAT + bi-directional glazing + manifest checks)."""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import bpy
from mathutils import Vector

REPO = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
ASSET_ID = "massing_purdue_center_for_regional_development_scho_a2375c9"
BLEND_PATH = os.path.join(REPO, "modular", "buildings", f"{ASSET_ID}.blend")
OUT_BASE = os.path.join(REPO, "audit", ASSET_ID, "second_pass")


def parse_rev() -> str:
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1 :]
        for i, a in enumerate(args):
            if a == "--rev" and i + 1 < len(args):
                return args[i + 1]
    return "r01"


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_glazing_bidirectional(scene: bpy.types.Scene, col: bpy.types.Collection) -> dict:
    """Bi-directional (0.02..0.45 m inward AND outward) 4-quadrant glazing raycast audit in rotated plane tangent space."""
    deps = bpy.context.evaluated_depsgraph_get()
    glass_obj = next((o for o in col.objects if o.name == "SCHO_Exterior_Glass"), None)
    if not glass_obj:
        return {"panes": 0, "blocked": 999, "details": ["SCHO_Exterior_Glass missing"]}
    mesh = glass_obj.data
    mw = glass_obj.matrix_world
    m3 = mw.to_3x3()
    blocked = []
    for pi, p in enumerate(mesh.polygons):
        verts = [mw @ mesh.vertices[vi].co for vi in p.vertices]
        c = sum(verts, Vector()) / len(verts)
        n = (m3 @ p.normal).normalized()
        # Horizontal tangent perpendicular to normal & Z
        t_horiz = Vector((-n.y, n.x, 0.0))
        if t_horiz.length < 1e-4:
            continue
        t_horiz.normalize()
        t_vert = Vector((0.0, 0.0, 1.0))
        h_vals = [(v - c).dot(t_horiz) for v in verts]
        z_vals = [(v - c).dot(t_vert) for v in verts]
        span_h = (max(h_vals) - min(h_vals)) * 0.24
        span_z = (max(z_vals) - min(z_vals)) * 0.24
        pane_hit = None
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                q = c + t_horiz * (s1 * span_h) + t_vert * (s2 * span_z)
                for label, dvec in (("outward", n), ("inward", -n)):
                    origin = q + dvec * 0.02
                    hit, loc, _, _, obj, _ = scene.ray_cast(deps, origin, dvec, distance=0.43)
                    if hit and obj != glass_obj:
                        dist = (loc - q).length
                        # Ignore slim window muntins strictly within 0.06 m of the glass sheet
                        if obj.name == "SCHO_Exterior_Trim" and dist < 0.06:
                            continue
                        pane_hit = {
                            "poly": pi,
                            "dir": label,
                            "pos": [round(v, 2) for v in q],
                            "hit_obj": obj.name,
                            "dist": round(dist, 3),
                        }
                        break
                if pane_hit:
                    break
            if pane_hit:
                break
        if pane_hit:
            blocked.append(pane_hit)
    return {"panes": len(mesh.polygons), "blocked": len(blocked), "details": blocked[:12]}


def _plane_basis(nc: Vector) -> tuple[Vector, Vector]:
    ref = Vector((0.0, 0.0, 1.0)) if abs(nc.z) < 0.9 else Vector((1.0, 0.0, 0.0))
    t1 = nc.cross(ref).normalized()
    t2 = nc.cross(t1).normalized()
    return t1, t2


def _poly_area_2d(pts: list[tuple[float, float]]) -> float:
    n = len(pts)
    if n < 3:
        return 0.0
    a = 0.0
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return 0.5 * a


def _clip_convex_2d(subject: list[tuple[float, float]], clip: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Exact Sutherland-Hodgman 2D convex polygon intersection (handles rotated +20.04 deg faces cleanly!)."""
    out = list(subject)
    if _poly_area_2d(clip) < 0:
        clip = list(reversed(clip))
    for i in range(len(clip)):
        if not out:
            return []
        ax, ay = clip[i]
        bx, by = clip[(i + 1) % len(clip)]
        ex, ey = bx - ax, by - ay
        inp = out
        out = []
        s = inp[-1]
        for e in inp:
            s_in = (ex * (s[1] - ay) - ey * (s[0] - ax)) >= -1e-7
            e_in = (ex * (e[1] - ay) - ey * (e[0] - ax)) >= -1e-7
            if e_in:
                if not s_in:
                    denom = (s[0] - e[0]) * ey - (s[1] - e[1]) * ex
                    if abs(denom) > 1e-12:
                        t = ((s[0] - ax) * ey - (s[1] - ay) * ex) / denom
                        out.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
                out.append(e)
            elif s_in:
                denom = (s[0] - e[0]) * ey - (s[1] - e[1]) * ex
                if abs(denom) > 1e-12:
                    t = ((s[0] - ax) * ey - (s[1] - ay) * ex) / denom
                    out.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
            s = e
    return out


def check_sat_coplanar(col: bpy.types.Collection) -> dict:
    """Exact 2D convex-polygon SAT coplanar same-facing overlap audit across all architectural meshes."""
    arch_objs = [o for o in col.objects if o.type == "MESH" and o.name not in ("SCHO_Site_Foliage", "SCHO_Exterior_Glass")]
    buckets: dict[tuple, list] = {}
    for o in arch_objs:
        mw = o.matrix_world
        m3 = mw.to_3x3()
        mesh = o.data
        for pi, p in enumerate(mesh.polygons):
            if p.area < 0.008:
                continue
            n = (m3 @ p.normal).normalized()
            if abs(n.x) >= abs(n.y) and abs(n.x) >= abs(n.z):
                sgn = 1.0 if n.x >= 0 else -1.0
            elif abs(n.y) >= abs(n.z):
                sgn = 1.0 if n.y >= 0 else -1.0
            else:
                sgn = 1.0 if n.z >= 0 else -1.0
            nc = n * sgn
            t1, t2 = _plane_basis(nc)
            vs = [mw @ mesh.vertices[vi].co for vi in p.vertices]
            d = nc.dot(vs[0])
            pts2d = [(v.dot(t1), v.dot(t2)) for v in vs]
            if _poly_area_2d(pts2d) < 0:
                pts2d.reverse()
            u0 = min(x for x, _ in pts2d); u1 = max(x for x, _ in pts2d)
            v0 = min(y for _, y in pts2d); v1 = max(y for _, y in pts2d)
            key = (round(nc.x, 2), round(nc.y, 2), round(nc.z, 2), round(d * 250.0))
            buckets.setdefault(key, []).append((o.name, pi, nc, d, u0, u1, v0, v1, n.dot(nc), pts2d, [round(x, 2) for x in sum(vs, Vector()) / len(vs)]))

    inter_hits, intra_hits = [], []
    for faces in buckets.values():
        nf = len(faces)
        if nf < 2:
            continue
        for i in range(nf):
            o1, p1, n1, d1, u0a, u1a, v0a, v1a, s1, poly1, c1 = faces[i]
            for j in range(i + 1, nf):
                o2, p2, n2, d2, u0b, u1b, v0b, v1b, s2, poly2, c2 = faces[j]
                if s1 * s2 < 0.0:
                    continue
                if abs(d1 - d2) > 0.003 or n1.dot(n2) < 0.999:
                    continue
                if min(u1a, u1b) - max(u0a, u0b) <= 0.015 or min(v1a, v1b) - max(v0a, v0b) <= 0.015:
                    continue
                inter = _clip_convex_2d(poly1, poly2)
                area = abs(_poly_area_2d(inter))
                if area > 0.004:
                    rec = {"o1": o1, "o2": o2, "area": round(area, 4), "d": round(d1, 3), "n": [round(n1.x, 2), round(n1.y, 2), round(n1.z, 2)], "c1": c1, "c2": c2}
                    if o1 == o2:
                        intra_hits.append(rec)
                    else:
                        inter_hits.append(rec)
    return {
        "sat_inter_count": len(inter_hits),
        "sat_intra_count": len(intra_hits),
        "inter_samples": inter_hits[:12],
        "intra_samples": intra_hits[:12],
    }


def main() -> None:
    rev = parse_rev()
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")

    # Building shell bounds (excluding site ground/foliage)
    xs, ys, zs = [], [], []
    shell_objs = [o for o in col.objects if o.type == "MESH" and "Site" not in o.name]
    for o in shell_objs:
        for corner in o.bound_box:
            w = o.matrix_world @ Vector(corner)
            xs.append(w.x)
            ys.append(w.y)
            zs.append(w.z)

    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    invis_lights = [o for o in lights if not o.visible_camera]
    glossy_lights = [o for o in lights if o.visible_glossy]
    leaked_cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    leaked_fonts = [f.name for f in bpy.data.fonts]
    external_libraries = [l.filepath for l in bpy.data.libraries]
    col_names = set(o.name for o in col.objects) if col else set()
    stray_objects = [o.name for o in bpy.data.objects if o.name not in col_names]
    nan_verts = 0
    for o in bpy.data.objects:
        if o.type == "MESH":
            for v in o.data.vertices:
                if not (math.isfinite(v.co.x) and math.isfinite(v.co.y) and math.isfinite(v.co.z)):
                    nan_verts += 1

    imgs = list(bpy.data.images)
    packed_imgs = [im for im in imgs if im.packed_file is not None]
    glass_res = check_glazing_bidirectional(scene, col)
    sat_res = check_sat_coplanar(col)

    checks = {
        "scene_name_ok": scene.name == f"Building_{ASSET_ID}",
        "collection_ok": col is not None and len(col.objects) >= 7,
        "root_at_origin": root is not None and root.location.length < 1e-4,
        "shell_bounds_local_ok": (-13.5 <= min(xs) <= -10.5) and (11.5 <= max(xs) <= 15.0) and (-12.5 <= min(ys) <= -9.5) and (9.5 <= max(ys) <= 12.5),
        "height_lidar_ok": 10.2 <= max(zs) <= 11.2,
        "all_images_packed": len(imgs) >= 19 and len(packed_imgs) == len(imgs),
        "all_lights_camera_invisible": len(lights) >= 12 and len(invis_lights) == len(lights),
        "all_lights_glossy_invisible": len(glossy_lights) == 0,
        "zero_leaked_cameras": len(leaked_cameras) == 0,
        "zero_leaked_fonts": len(leaked_fonts) == 0,
        "zero_external_libraries": len(external_libraries) == 0,
        "zero_stray_objects": len(stray_objects) == 0,
        "zero_nan_verts": nan_verts == 0,
        "glazing_zero_blocked": glass_res["panes"] >= 20 and glass_res["blocked"] == 0,
        "sat_zero_inter": sat_res["sat_inter_count"] == 0,
        "sat_zero_intra": sat_res["sat_intra_count"] == 0,
    }
    report = {
        "asset_id": ASSET_ID,
        "revision": rev,
        "blend_sha256": sha256_file(BLEND_PATH),
        "blend_size_mb": round(os.path.getsize(BLEND_PATH) / 1e6, 3),
        "objects": sorted(o.name for o in col.objects),
        "shell_bounds_local": {
            "x": [round(min(xs), 3), round(max(xs), 3)],
            "y": [round(min(ys), 3), round(max(ys), 3)],
            "z": [round(min(zs), 3), round(max(zs), 3)],
        },
        "images_count": len(imgs),
        "images_packed": len(packed_imgs),
        "lights_count": len(lights),
        "visible_glossy_lights": len(glossy_lights),
        "leaked_cameras": leaked_cameras,
        "leaked_fonts": leaked_fonts,
        "external_libraries": external_libraries,
        "stray_objects": stray_objects,
        "nan_verts": nan_verts,
        "glazing": glass_res,
        "sat": sat_res,
        "checks": checks,
        "PASS_ALL": all(checks.values()),
    }

    out_dir = os.path.join(OUT_BASE, rev)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "fresh_open_check.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))
    if not report["PASS_ALL"]:
        sys.exit(2)


if __name__ == "__main__":
    main()
