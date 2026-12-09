"""Strict reopened technical audit for Campus Edge on Pierce (massing_campus_edge_343e3d8).
Mirrors verifier's exact ORIGIN-centered per-face polygon SAT (<= 6.0 mm, inter & intra-object)
and full exterior glazing raycast unobstructed check!"""
import bpy
import sys
import json
import math
import hashlib
from pathlib import Path
from mathutils import Vector

ASSET_ID = "massing_campus_edge_343e3d8"
BLEND = f"modular/buildings/{ASSET_ID}.blend"


def basis_from_normal(n):
    ref = Vector((0.0, 0.0, 1.0)) if abs(n.z) < 0.9 else Vector((1.0, 0.0, 0.0))
    u = n.cross(ref).normalized()
    v = n.cross(u).normalized()
    return u, v


def poly_clip_2d(subj, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / den
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    out = list(subj)
    for i in range(len(clip)):
        if not out:
            return []
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp = out
        out = []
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


def area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return 0.5 * a


def main():
    out_path = None
    if "--out" in sys.argv:
        out_path = sys.argv[sys.argv.index("--out") + 1]

    sha = hashlib.sha256(Path(BLEND).read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    scene = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")

    col_objs = list(col.all_objects) if col else []
    stray = [o.name for o in bpy.data.objects if o not in col_objs]
    cams = [o.name for o in bpy.data.objects if o.type == 'CAMERA']
    fonts = [o.name for o in bpy.data.objects if o.type == 'FONT']
    meshes = [o for o in col_objs if o.type == 'MESH']
    lights = [o for o in col_objs if o.type == 'LIGHT']
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]
    packed = sum(1 for im in bpy.data.images if im.packed_file is not None)
    unpacked = [im.name for im in bpy.data.images if im.packed_file is None and im.source == 'FILE']
    libs = [l.filepath for l in bpy.data.libraries]

    total_v = sum(len(o.data.vertices) for o in meshes)
    total_f = sum(len(o.data.polygons) for o in meshes)

    # Bounds
    xs, ys, zs = [], [], []
    for o in meshes:
        mw = o.matrix_world
        for c in o.bound_box:
            w = mw @ Vector(c)
            xs.append(w.x); ys.append(w.y); zs.append(w.z)

    # Exact Verifier-Mirrored Polygon SAT <= 6.0 mm (area >= 0.004 m^2)
    # Extract all faces with area >= 0.004 m^2, bucket by quantized normal & plane_d
    faces = []
    for o in meshes:
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = o.data
        mats = [m.name if m else "NONE" for m in me.materials]
        wverts = [mw @ v.co for v in me.vertices]
        for poly in me.polygons:
            if poly.area < 0.004:
                continue
            pts = [wverts[vi] for vi in poly.vertices]
            n = (nm @ poly.normal).normalized()
            if n.length < 0.5:
                continue
            d = n.dot(pts[0])
            mname = mats[poly.material_index] if poly.material_index < len(mats) else "NONE"
            wbb = (min(p.x for p in pts), max(p.x for p in pts),
                   min(p.y for p in pts), max(p.y for p in pts),
                   min(p.z for p in pts), max(p.z for p in pts))
            faces.append((o.name, mname, n, d, pts, wbb))

    # Spatial hash by quantized normal (0.04) and d (0.012 m)
    buckets = {}
    for idx, f in enumerate(faces):
        n, d = f[2], f[3]
        key = (round(n.x * 25), round(n.y * 25), round(n.z * 25), int(math.floor(d / 0.012)))
        buckets.setdefault(key, []).append(idx)

    diff_hits = []
    same_hits = []
    checked = set()

    def check_pair(a, b):
        pair = (a, b) if a < b else (b, a)
        if pair in checked:
            return
        checked.add(pair)
        fa, fb = faces[a], faces[b]
        if fa[2].dot(fb[2]) < 0.999:
            return
        # 3D world AABB reject (with 7 mm pad) before shared-basis projection!
        wa, wb = fa[5], fb[5]
        if (wa[1] < wb[0] - 0.007 or wb[1] < wa[0] - 0.007 or
            wa[3] < wb[2] - 0.007 or wb[3] < wa[2] - 0.007 or
            wa[5] < wb[4] - 0.007 or wb[5] < wa[4] - 0.007):
            return
        # Exact plane distance using face A's normal & origin
        p0 = fa[4][0]
        n = fa[2]
        dist = abs((fb[4][0] - p0).dot(n))
        if dist > 0.006:
            return
        # Project BOTH polygons into the EXACT SAME shared basis (u, v) centered at p0!
        u, v = basis_from_normal(n)
        pa2 = [((p - p0).dot(u), (p - p0).dot(v)) for p in fa[4]]
        pb2 = [((p - p0).dot(u), (p - p0).dot(v)) for p in fb[4]]
        if area_2d(pa2) < 0:
            pa2.reverse()
        if area_2d(pb2) < 0:
            pb2.reverse()
        inter = poly_clip_2d(pa2, pb2)
        ov = abs(area_2d(inter))
        if ov >= 0.004:
            rec = {"obj_a": fa[0], "mat_a": fa[1], "obj_b": fb[0], "mat_b": fb[1],
                   "dist_mm": round(dist * 1000, 2), "area_m2": round(ov, 4)}
            if fa[1] != fb[1]:
                diff_hits.append(rec)
            else:
                same_hits.append(rec)

    for (kx, ky, kz, kd), idxs in buckets.items():
        for d_off in (-1, 1):
            cand_nb = buckets.get((kx, ky, kz, kd + d_off))
            if cand_nb:
                for a in idxs:
                    for b in cand_nb:
                        check_pair(a, b)
        for ii in range(len(idxs)):
            a = idxs[ii]
            for jj in range(ii + 1, len(idxs)):
                check_pair(a, idxs[jj])

    # Exterior glazing raycast check (all CE_Glass_Ext faces -> cast short ray +/- 0.14 m along normal!)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    blocked_glass = []
    total_glass = 0
    for o in meshes:
        if "Win" not in o.name:
            continue
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = o.data
        mats = [m.name if m else "" for m in me.materials]
        for poly in me.polygons:
            mname = mats[poly.material_index] if poly.material_index < len(mats) else ""
            if mname != "CE_Glass_Ext" or poly.area < 0.04:
                continue
            total_glass += 1
            c = mw @ poly.center
            n = (nm @ poly.normal).normalized()
            # Cast outward 0.10 m from slightly outside pane (0.015 m)
            hit, loc, hn, fi, ho, hm = scene.ray_cast(depsgraph, c + n * 0.015, n, distance=0.10)
            if hit and ho != o:
                blocked_glass.append({"obj": o.name, "hit": ho.name, "dist": round((loc - c).length, 3), "pt": [round(x, 2) for x in c]})

    rep = {
        "sha256": sha,
        "scene": scene.name,
        "collection": col.name if col else None,
        "root": root.name if root else None,
        "root_loc": [round(x, 4) for x in root.location] if root else None,
        "mesh_count": len(meshes),
        "verts": total_v,
        "faces": total_f,
        "light_count": len(lights),
        "bad_lights": bad_lights,
        "stray": stray,
        "cameras": cams,
        "fonts": fonts,
        "packed_images": packed,
        "unpacked_images": unpacked,
        "external_libs": libs,
        "bounds_m": {"x": [round(min(xs), 4), round(max(xs), 4)],
                     "y": [round(min(ys), 4), round(max(ys), 4)],
                     "z": [round(min(zs), 4), round(max(zs), 4)]},
        "sat_6mm_diff_count": len(diff_hits),
        "sat_6mm_same_count": len(same_hits),
        "sat_diff_samples": diff_hits[:12],
        "sat_same_samples": same_hits[:12],
        "glass_checked": total_glass,
        "blocked_glass_count": len(blocked_glass),
        "blocked_glass_samples": blocked_glass[:10],
    }

    print("=== CAMPUS EDGE ON PIERCE AUDIT SUMMARY ===")
    print(f"SHA256:       {sha}")
    print(f"Contract:     scene={rep['scene']} col={rep['collection']} root={rep['root']}@{rep['root_loc']}")
    print(f"Counts:       {len(meshes)} meshes ({total_v:,} v, {total_f:,} f), {len(lights)} lights (bad={len(bad_lights)}), stray={len(stray)}, cams={len(cams)}")
    print(f"Images/Libs:  packed={packed}, unpacked={len(unpacked)}, libs={len(libs)}")
    print(f"Bounds (m):   X={rep['bounds_m']['x']} Y={rep['bounds_m']['y']} Z={rep['bounds_m']['z']}")
    from collections import Counter
    print(f"SAT <=6.0mm:  diff_mat={len(diff_hits)}  same_mat={len(same_hits)}")
    dc = Counter((h["obj_a"], h["mat_a"], h["obj_b"], h["mat_b"]) for h in diff_hits)
    sc = Counter((h["obj_a"], h["mat_a"], h["obj_b"], h["mat_b"]) for h in same_hits)
    for k, cnt in dc.most_common(12):
        print(f"  DIFF x{cnt:4d}: {k}")
    for k, cnt in sc.most_common(12):
        print(f"  SAME x{cnt:4d}: {k}")
    print(f"Glazing:      blocked={len(blocked_glass)} / {total_glass}")
    for b in blocked_glass[:6]:
        print("  BLK:", b)

    if out_path:
        Path(out_path).parent.mkdir(parents=True, exist_ok=True)
        Path(out_path).write_text(json.dumps(rep, indent=2))


if __name__ == "__main__":
    main()
