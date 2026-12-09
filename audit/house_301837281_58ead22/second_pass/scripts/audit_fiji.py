"""Strict Reopened Geometry, SAT (<= 6.0 mm, diff & same-mat incl. intra-object),
Glazing Clearance (BVH @ 0.45 m), Lighting & Contract Auditor for Phi Gamma Delta (FID 787).
"""
import bpy
import bmesh
import hashlib
import json
import math
import os
import sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_REL = "modular/buildings/massing_house_301837281_58ead22.blend"
SAT_DIST_MM = 6.0
MIN_AREA_M2 = 0.004

def parse_out():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    out = "audit/massing_house_301837281_58ead22/second_pass/revision_r01/audit_r01.json"
    for i, a in enumerate(argv):
        if a == "--out" and i + 1 < len(argv):
            out = argv[i + 1]
    return out

def clip_poly_2d(subject, clipper):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9
    def inter(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-12:
            return p2
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / den
        return (p1[0] + t * dx1, p1[1] + t * dy1)
    out = list(subject)
    for i in range(len(clipper)):
        if not out:
            break
        a = clipper[i - 1]
        b = clipper[i]
        inp = out
        out = []
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(inter(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(inter(s, e, a, b))
            s = e
    return out

def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)

def basis_from_normal(n):
    up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    u = n.cross(up).normalized()
    v = n.cross(u).normalized()
    return u, v

def run_audit():
    out_rel = parse_out()
    asset_abs = os.path.abspath(ASSET_REL)
    sha256 = hashlib.sha256(open(asset_abs, "rb").read()).hexdigest()

    bpy.ops.wm.open_mainfile(filepath=asset_abs)
    scene = bpy.context.scene
    col = bpy.data.collections.get("Asset_massing_house_301837281_58ead22")
    root = bpy.data.objects.get("AssetRoot_massing_house_301837281_58ead22")
    col_objs = set(col.objects) if col else set()
    stray = [o.name for o in bpy.data.objects if o not in col_objs]
    cams = [o.name for o in bpy.data.objects if o.type == 'CAMERA']
    fonts = [o.name for o in bpy.data.objects if o.type == 'FONT']
    lights = [o for o in col_objs if o.type == 'LIGHT']
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]
    meshes = [o for o in col_objs if o.type == 'MESH']

    packed_imgs = [im.name for im in bpy.data.images if im.packed_file is not None]
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.source == 'FILE']
    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    # Bounds & polygon collection
    bmin = [1e9, 1e9, 1e9]
    bmax = [-1e9, -1e9, -1e9]
    total_v = 0
    total_f = 0

    # Group faces by quantized normal for fast exact polygon SAT (diff-mat & same-mat incl. intra-object!)
    buckets = {}
    glass_panes = []
    bvh_verts = []
    bvh_polys = []

    for oi, o in enumerate(meshes):
        mw = o.matrix_world
        me = o.data
        total_v += len(me.vertices)
        total_f += len(me.polygons)
        wverts = [mw @ v.co for v in me.vertices]
        for wv in wverts:
            for k in range(3):
                if wv[k] < bmin[k]: bmin[k] = wv[k]
                if wv[k] > bmax[k]: bmax[k] = wv[k]

        # Determine if glass object/material
        mats = [m.name if m else "NONE" for m in me.materials]
        base_idx = len(bvh_verts)
        is_glass_obj = any("Glass" in m for m in mats)
        if not is_glass_obj:
            bvh_verts.extend(wverts)
            for p in me.polygons:
                bvh_polys.append(tuple(base_idx + vi for vi in p.vertices))

        for pi, p in enumerate(me.polygons):
            mat_name = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            pts3 = [wverts[vi] for vi in p.vertices]
            if len(pts3) < 3:
                continue
            n = (pts3[1] - pts3[0]).cross(pts3[2] - pts3[0])
            ln = n.length
            if ln < 1e-8:
                continue
            n /= ln
            area = p.area
            if area < MIN_AREA_M2:
                continue
            d = n.dot(pts3[0])

            # Check if exterior glazing pane
            if "Glass_Arch" in mat_name and abs(n.z) < 0.25 and area >= 0.08:
                c = sum(pts3, Vector((0, 0, 0))) / len(pts3)
                glass_panes.append((o.name, mat_name, c, n, area))

            # Mirror verifier exact ORIGIN-referenced per-face SAT bucket (round(n*20))!
            origin_w = Vector((-442.7198, 397.6231, 0.0))
            c3 = sum(pts3, Vector((0, 0, 0))) / len(pts3)
            d = n.dot(c3 - origin_w)
            qn = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            u, v = basis_from_normal(n)
            pts2 = [((pt - origin_w).dot(u), (pt - origin_w).dot(v)) for pt in pts3]
            # Ensure CCW in 2D
            s2 = sum(pts2[i][0] * pts2[(i + 1) % len(pts2)][1] - pts2[(i + 1) % len(pts2)][0] * pts2[i][1] for i in range(len(pts2)))
            if s2 < 0:
                pts2.reverse()
            u0 = min(x for x, _ in pts2); u1 = max(x for x, _ in pts2)
            v0 = min(y for _, y in pts2); v1 = max(y for _, y in pts2)
            if "Glass" in mat_name or "Glazing" in mat_name:
                continue
            buckets.setdefault(qn, []).append((d, u0, u1, v0, v1, pts2, oi, o.name, mat_name, n, c3))

    # Exact 2D-clipped SAT @ <= 6.0 mm (diff-mat AND same-mat incl. intra-object!)
    diff_hits = []
    same_hits = []
    thresh_m = SAT_DIST_MM / 1000.0
    for qn, flist in buckets.items():
        flist.sort(key=lambda x: x[0])
        nf = len(flist)
        for i in range(nf):
            di, u0i, u1i, v0i, v1i, p2i, oii, oni, mi, ni, c3i = flist[i]
            for j in range(i + 1, nf):
                dj, u0j, u1j, v0j, v1j, p2j, oij, onj, mj, nj, c3j = flist[j]
                if dj - di > 0.08:  # generous sort window accounting for world-coord float32 lever arm
                    break
                if u1i <= u0j + 1e-4 or u1j <= u0i + 1e-4 or v1i <= v0j + 1e-4 or v1j <= v0i + 1e-4:
                    continue
                if ni.dot(nj) < 0.995:
                    continue
                dist_m = abs((c3j - c3i).dot(ni))
                if dist_m > thresh_m:
                    continue
                clipped = clip_poly_2d(p2i, p2j)
                ov_area = poly_area_2d(clipped)
                if ov_area >= MIN_AREA_M2:
                    rec = {
                        "obj_a": oni, "mat_a": mi,
                        "obj_b": onj, "mat_b": mj,
                        "dist_mm": round(dist_m * 1000.0, 2),
                        "area_m2": round(ov_area, 4),
                        "normal": [round(ni.x, 3), round(ni.y, 3), round(ni.z, 3)],
                        "plane_d": round(di, 3),
                    }
                    if mi != mj:
                        diff_hits.append(rec)
                    else:
                        same_hits.append(rec)

    # BVH exterior glazing clearance check (raycast inward/outward 0.04..0.45 m from pane center)
    bvh = BVHTree.FromPolygons(bvh_verts, bvh_polys) if bvh_polys else None
    blocked = []
    if bvh:
        for oname, mname, c, n, area in glass_panes:
            # Cast along +n and -n; an unobstructed exterior pane should be clear on BOTH sides (skip frame hits within 0.03m)
            for sgn in (1.0, -1.0):
                hit_loc, hit_no, hit_idx, hit_dist = bvh.ray_cast(c + n * (sgn * 0.035), n * sgn, 0.42)
                if hit_loc is not None:
                    # Only count if it hits a broad opaque blocker perpendicular to ray
                    if abs(hit_no.dot(n)) > 0.35:
                        blocked.append({
                            "obj": oname, "center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                            "dir": [round(n.x * sgn, 2), round(n.y * sgn, 2), round(n.z * sgn, 2)],
                            "dist_m": round(hit_dist + 0.035, 3),
                        })
                        break

    rep = {
        "asset": ASSET_REL,
        "sha256": sha256,
        "scene": scene.name,
        "collection": col.name if col else None,
        "root": root.name if root else None,
        "root_loc": [round(v, 4) for v in root.location] if root else None,
        "object_count": len(col_objs),
        "mesh_count": len(meshes),
        "light_count": len(lights),
        "bad_visible_lights": bad_lights,
        "stray_objects": stray,
        "cameras": cams,
        "fonts": fonts,
        "materials": len(bpy.data.materials),
        "packed_images": len(packed_imgs),
        "unpacked_images": unpacked_imgs,
        "external_libs": ext_libs,
        "verts": total_v,
        "faces": total_f,
        "world_bounds_m": [[round(bmin[i], 4), round(bmax[i], 4)] for i in range(3)],
        "sat_diff_mat_count": len(diff_hits),
        "sat_same_mat_count": len(same_hits),
        "sat_diff_mat_sample": diff_hits[:25],
        "sat_same_mat_sample": same_hits[:25],
        "glazing_total_panes": len(glass_panes),
        "glazing_blocked_count": len(blocked),
        "glazing_blocked_sample": blocked[:20],
    }
    os.makedirs(os.path.dirname(os.path.abspath(out_rel)), exist_ok=True)
    with open(os.path.abspath(out_rel), "w") as f:
        json.dump(rep, f, indent=2)

    print("=== PHI GAMMA DELTA (FID 787) AUDIT SUMMARY ===")
    print(f"SHA256:       {sha256}")
    print(f"Contract:     scene={rep['scene']} col={rep['collection']} root={rep['root']}@{rep['root_loc']}")
    print(f"Counts:       {rep['mesh_count']} meshes ({total_v:,} v, {total_f:,} f), {rep['light_count']} lights (bad={len(bad_lights)}), stray={len(stray)}, cams={len(cams)}")
    print(f"Images/Libs:  packed={rep['packed_images']}, unpacked={len(unpacked_imgs)}, libs={len(ext_libs)}")
    print(f"Bounds (m):   X={rep['world_bounds_m'][0]} Y={rep['world_bounds_m'][1]} Z={rep['world_bounds_m'][2]}")
    print(f"SAT <=6.0mm:  diff_mat={len(diff_hits)}  same_mat={len(same_hits)}")
    for h in diff_hits[:8]: print("  DIFF:", h)
    for h in same_hits[:8]: print("  SAME:", h)
    print(f"Glazing:      blocked={len(blocked)} / {len(glass_panes)}")
    for b in blocked[:8]: print("  BLK:", b)

if __name__ == "__main__":
    run_audit()
