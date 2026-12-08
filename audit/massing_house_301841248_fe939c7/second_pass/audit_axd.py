#!/usr/bin/env python3
"""Exact reopen + @verifier-2 Sutherland-Hodgman true-2D SAT coplanar overlap audit for Alpha Xi Delta."""
import bpy
import json
import hashlib
import math
import sys
from collections import Counter
from pathlib import Path
from mathutils import Vector

ASSET_ID = "massing_house_301841248_fe939c7"
BLEND_PATH = Path(f"modular/buildings/{ASSET_ID}.blend").resolve()


def poly_2d_clip_area(poly_a, poly_b):
    def ensure_ccw(poly):
        a2 = 0.0
        n = len(poly)
        for i in range(n):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % n]
            a2 += x1 * y2 - x2 * y1
        return list(reversed(poly)) if a2 < 0 else poly

    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def isect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / den
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    out = ensure_ccw(poly_a)
    clip = ensure_ccw(poly_b)
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        inp = out
        out = []
        if not inp:
            return 0.0
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(isect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(isect(s, e, a, b))
            s = e
    if len(out) < 3:
        return 0.0
    a2 = 0.0
    for i in range(len(out)):
        x1, y1 = out[i]
        x2, y2 = out[(i + 1) % len(out)]
        a2 += x1 * y2 - x2 * y1
    return abs(a2) * 0.5


def main():
    out_json = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    out_json.parent.mkdir(parents=True, exist_ok=True)
    sha = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))

    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    col_objs = list(col.all_objects) if col else []
    col_set = set(col_objs)
    leaked = [o.name for o in bpy.context.scene.objects if o not in col_set]
    cams = [o.name for o in col_objs if o.type == "CAMERA"]
    lights = [o for o in col_objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]
    meshes = [o for o in col_objs if o.type == "MESH"]
    unpacked = [img.name for img in bpy.data.images if img.packed_file is None and img.filepath]
    packed_imgs = sorted([img.name for img in bpy.data.images if img.packed_file is not None])
    libs = [lib.filepath for lib in bpy.data.libraries]

    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    total_verts = 0
    total_faces = 0
    for o in meshes:
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            for i in range(3):
                mn[i] = min(mn[i], w[i])
                mx[i] = max(mx[i], w[i])

    # Exact @verifier-2 Sutherland-Hodgman 2D-clipped SAT audit
    planes = {}
    for o in meshes:
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = o.data
        mats = [m.name if m else "NONE" for m in me.materials]
        verts_w = [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            if p.area < 0.005:
                continue
            n = (nm @ p.normal).normalized()
            c = mw @ p.center
            if c.z <= 0.015 and n.z < -0.95:
                continue
            pts = [verts_w[vi] for vi in p.vertices]
            d = n.dot(pts[0])
            mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            if abs(n.z) > 0.9:
                ax1, ax2 = Vector((1, 0, 0)), Vector((0, 1, 0))
            else:
                ax1 = n.cross(Vector((0, 0, 1))).normalized()
                ax2 = n.cross(ax1).normalized()
            p2d = [(q.dot(ax1), q.dot(ax2)) for q in pts]
            u0 = min(q[0] for q in p2d); u1 = max(q[0] for q in p2d)
            v0 = min(q[1] for q in p2d); v1 = max(q[1] for q in p2d)
            b_idx = round(d / 0.005)
            nk = (round(n.x, 2), round(n.y, 2), round(n.z, 2))
            planes.setdefault((nk, b_idx), []).append((o.name, mname, u0, u1, v0, v1, p2d, d, c, n))

    diff_pairs = []
    same_pairs = []
    diff_groups = Counter()
    diff_group_samples = {}
    seen = set()
    for (nk, b_idx), faces in planes.items():
        neighbors = list(faces) + list(planes.get((nk, b_idx + 1), []))
        nf = len(faces)
        nn = len(neighbors)
        for i in range(nf):
            o1, m1, a0, a1, b0, b1, p1, d1, c1, n1 = faces[i]
            for j in range(i + 1, nn):
                o2, m2, c0, cc1, e0, e1, p2, d2, c2, n2 = neighbors[j]
                if n1.dot(n2) < 0.995 or abs(d1 - d2) > 0.005:
                    continue
                if min(a1, cc1) - max(a0, c0) <= 0.008 or min(b1, e1) - max(b0, e0) <= 0.008:
                    continue
                area = poly_2d_clip_area(p1, p2)
                if area >= 0.005:
                    sig = (tuple(sorted([m1, m2])), round(c1.x, 2), round(c1.y, 2), round(c1.z, 2))
                    if sig in seen:
                        continue
                    seen.add(sig)
                    entry = f"{o1}[{m1}] vs {o2}[{m2}] area={area:.4f}m2 @ ({c1.x:.2f},{c1.y:.2f},{c1.z:.2f}) n=({n1.x:.1f},{n1.y:.1f},{n1.z:.1f})"
                    if m1 != m2:
                        diff_pairs.append(entry)
                        gk = f"{o1}[{m1}] vs {o2}[{m2}]"
                        diff_groups[gk] += 1
                        diff_group_samples.setdefault(gk, []).append(entry)
                    elif o1 != o2:
                        same_pairs.append(entry)

    rep = {
        "asset": f"modular/buildings/{ASSET_ID}.blend",
        "sha256": sha,
        "scene": bpy.context.scene.name,
        "collection": f"Asset_{ASSET_ID}",
        "total_objects": len(col_objs),
        "mesh_objects": len(meshes),
        "light_objects": len(lights),
        "leaked_objects": leaked,
        "cameras": cams,
        "bad_visible_lights": bad_lights,
        "packed_images": packed_imgs,
        "unpacked_images": unpacked,
        "external_libraries": libs,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "bounds_min": [round(v, 4) for v in mn],
        "bounds_max": [round(v, 4) for v in mx],
        "visible_true_2d_sat_diff_overlaps": len(diff_pairs),
        "visible_true_2d_sat_same_overlaps": len(same_pairs),
        "diff_group_counts": dict(diff_groups.most_common()),
        "diff_group_samples": {k: v[:3] for k, v in diff_group_samples.items()},
        "same_overlap_samples": same_pairs[:20],
    }
    out_json.write_text(json.dumps(rep, indent=2), encoding="utf-8")
    print(json.dumps(rep, indent=2))


if __name__ == "__main__":
    main()
