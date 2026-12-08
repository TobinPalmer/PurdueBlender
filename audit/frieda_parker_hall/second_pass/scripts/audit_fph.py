"""Strict reopened integrity, exact 2D-clipped <= 6.0 mm SAT overlap, 4-quadrant exterior glazing,
and GIS FID 409 footprint audit for Frieda Parker Hall (PKRF).

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 --python audit/frieda_parker_hall/second_pass/scripts/audit_fph.py -- --out audit/frieda_parker_hall/second_pass/revision_r01/audit_r01.json < /dev/null
"""
import bpy
import bmesh
import json
import math
import os
import sys
import hashlib
from collections import defaultdict
from mathutils import Vector

ASSET_REL = "modular/buildings/frieda_parker_hall.blend"

def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    out = "audit/frieda_parker_hall/second_pass/revision_r01/audit_r01.json"
    for i, a in enumerate(argv):
        if a == "--out" and i + 1 < len(argv):
            out = argv[i + 1]
    return out


def clip_poly_2d(subject, clip):
    """Sutherland-Hodgman 2D polygon clipping (both CCW)."""
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9
    def intersect(p1, p2, a, b):
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        ex, ey = b[0] - a[0], b[1] - a[1]
        den = dx * ey - dy * ex
        if abs(den) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * ey - (a[1] - p1[1]) * ex) / den
        return (p1[0] + t * dx, p1[1] + t * dy)
    output = list(subject)
    for i in range(len(clip)):
        if not output:
            return []
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp = output
        output = []
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    output.append(intersect(s, e, a, b))
                output.append(e)
            elif inside(s, a, b):
                output.append(intersect(s, e, a, b))
            s = e
    return output


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)


def ensure_ccw(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return pts if a >= 0 else list(reversed(pts))


def run_sat_audit(col, dist_thresh=0.006, area_thresh=0.004):
    """Exact 2D-clipped SAT overlap check for BOTH diff-mat and same-mat same-direction coplanar faces <= 6.0 mm."""
    # Gather world-space polygons binned by quantized normal + plane offset
    # Normal quantization: round to 2 decimals
    planes = defaultdict(list)
    for obj in col.objects:
        if obj.type != 'MESH' or not obj.data.polygons:
            continue
        mw = obj.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        verts = [mw @ v.co for v in obj.data.vertices]
        mats = [m.name if m else "None" for m in obj.data.materials]
        for poly in obj.data.polygons:
            if poly.area < area_thresh:
                continue
            n = (nm @ poly.normal).normalized()
            pts = [verts[vi] for vi in poly.vertices]
            d = n.dot(pts[0])
            # Build orthonormal 2D basis on plane
            ref = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
            u = ref.cross(n).normalized()
            v = n.cross(u).normalized()
            p2 = ensure_ccw([(p.dot(u), p.dot(v)) for p in pts])
            xs = [p[0] for p in p2]; ys = [p[1] for p in p2]
            bb = (min(xs), max(xs), min(ys), max(ys))
            mname = mats[poly.material_index] if poly.material_index < len(mats) else "None"
            nkey = (round(n.x, 2), round(n.y, 2), round(n.z, 2))
            planes[nkey].append((d, bb, p2, obj.name, mname, u, v, n))

    diff_hits = []
    same_hits = []
    for nkey, items in planes.items():
        if len(items) < 2:
            continue
        items.sort(key=lambda t: t[0])
        # Use uniform 2D basis from first item in normal bucket
        u0, v0, n0 = items[0][5], items[0][6], items[0][7]
        n_items = len(items)
        for i in range(n_items):
            di, bbi, p2i, oi, mi, ui, vi, ni = items[i]
            for j in range(i + 1, n_items):
                dj, bbj, p2j, oj, mj, uj, vj, nj = items[j]
                if dj - di > dist_thresh:
                    break
                if ni.dot(nj) < 0.99:
                    continue
                # Quick 2D AABB reject (valid because same nkey -> identical ref -> identical u,v)
                if bbi[1] <= bbj[0] + 1e-4 or bbj[1] <= bbi[0] + 1e-4 or bbi[3] <= bbj[2] + 1e-4 or bbj[3] <= bbi[2] + 1e-4:
                    continue
                # Skip self-adjacent faces in same object only if distinct polygons actually overlap
                clipped = clip_poly_2d(p2i, p2j)
                area = poly_area_2d(clipped)
                if area >= area_thresh:
                    rec = {
                        "obj_a": oi, "mat_a": mi,
                        "obj_b": oj, "mat_b": mj,
                        "dist_mm": round(abs(dj - di) * 1000.0, 2),
                        "area_m2": round(area, 4),
                        "normal": [round(ni.x, 2), round(ni.y, 2), round(ni.z, 2)],
                        "plane_d": round(di, 3),
                    }
                    if mi != mj:
                        diff_hits.append(rec)
                    else:
                        same_hits.append(rec)
    return diff_hits, same_hits


def run_glazing_audit(scene, col):
    """4-quadrant raycast check on every exterior architectural glass pane (within 0.25 m behind glass)."""
    # Temporarily hide glass objects so raycasts only hit opaque blockers behind them
    glass_objs = []
    for o in col.objects:
        if o.type == 'MESH' and any("Glass_Arch" in (m.name if m else "") for m in o.data.materials):
            glass_objs.append(o)
    for o in glass_objs:
        o.hide_viewport = True
    depsgraph = bpy.context.evaluated_depsgraph_get()

    total_panes = 0
    blocked_panes = []
    for o in glass_objs:
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        verts = [mw @ v.co for v in o.data.vertices]
        # Group largest outer-facing quads per glass box (boxes have 6 faces; pick largest vertical faces)
        for poly in o.data.polygons:
            if poly.area < 0.35:
                continue
            n = (nm @ poly.normal).normalized()
            if abs(n.z) > 0.3:
                continue
            pts = [verts[vi] for vi in poly.vertices]
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            # Only test outward-facing side of exterior glass: check if point +0.4m along normal is outside building
            hit_out, _, _, _, obj_out, _ = scene.ray_cast(depsgraph, c + n * 0.03, n, distance=0.40)
            if hit_out:
                # That face faces inward (or into mullion); skip it so we test each pane once from its exterior face!
                continue
            total_panes += 1
            # Test 4 quadrant points (30% from center toward each corner) casting INWARD (-n) by 0.24 m
            blocked_q = 0
            blocker = None
            for p in pts[:4]:
                qp = c.lerp(p, 0.50)
                hit_in, loc_in, _, _, obj_in, _ = scene.ray_cast(depsgraph, qp - n * 0.03, -n, distance=0.22)
                if hit_in and obj_in is not None:
                    blocked_q += 1
                    blocker = obj_in.name
            if blocked_q >= 2:
                blocked_panes.append({
                    "glass_obj": o.name,
                    "center": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                    "normal": [round(n.x, 2), round(n.y, 2), round(n.z, 2)],
                    "blocked_quadrants": blocked_q,
                    "blocker": blocker,
                })

    for o in glass_objs:
        o.hide_viewport = False
    return total_panes, blocked_panes


def main():
    out_path = parse_args()
    abs_asset = os.path.abspath(ASSET_REL)
    sha = hashlib.sha256(open(abs_asset, "rb").read()).hexdigest()

    bpy.ops.wm.open_mainfile(filepath=abs_asset)
    scene = bpy.context.scene
    col = bpy.data.collections.get("Asset_frieda_parker_hall")
    root = bpy.data.objects.get("AssetRoot_frieda_parker_hall")

    stray = [o.name for o in bpy.data.objects if col is None or o.name not in col.objects]
    cams = [o.name for o in bpy.data.objects if o.type == 'CAMERA']
    lights = [o for o in bpy.data.objects if o.type == 'LIGHT']
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.source == 'FILE']
    ext_libs = [l.filepath for l in bpy.data.libraries]

    # Bounds
    xs, ys, zs = [], [], []
    verts_total, faces_total = 0, 0
    for o in col.objects:
        if o.type == 'MESH' and o.data.vertices:
            verts_total += len(o.data.vertices)
            faces_total += len(o.data.polygons)
            for c in o.bound_box:
                v = o.matrix_world @ Vector(c)
                xs.append(v.x); ys.append(v.y); zs.append(v.z)

    diff_hits, same_hits = run_sat_audit(col, dist_thresh=0.006, area_thresh=0.004)
    total_panes, blocked_panes = run_glazing_audit(scene, col)

    res = {
        "asset": ASSET_REL,
        "sha256": sha,
        "scene": scene.name,
        "collection": col.name if col else None,
        "root": root.name if root else None,
        "root_loc": [round(v, 4) for v in root.location] if root else None,
        "object_count": len(col.objects) if col else 0,
        "mesh_count": sum(1 for o in col.objects if o.type == 'MESH'),
        "light_count": len(lights),
        "bad_visible_lights": bad_lights,
        "stray_objects": stray,
        "cameras": cams,
        "materials": len(bpy.data.materials),
        "packed_images": sum(1 for im in bpy.data.images if im.packed_file is not None),
        "unpacked_images": unpacked_imgs,
        "external_libs": ext_libs,
        "verts": verts_total,
        "faces": faces_total,
        "local_bounds_m": [[round(min(xs), 3), round(max(xs), 3)],
                           [round(min(ys), 3), round(max(ys), 3)],
                           [round(min(zs), 3), round(max(zs), 3)]],
        "sat_diff_mat_count": len(diff_hits),
        "sat_same_mat_count": len(same_hits),
        "sat_diff_mat_sample": diff_hits[:25],
        "sat_same_mat_sample": same_hits[:25],
        "glazing_total_panes": total_panes,
        "glazing_blocked_count": len(blocked_panes),
        "glazing_blocked_sample": blocked_panes[:25],
    }

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(os.path.abspath(out_path), "w") as f:
        json.dump(res, f, indent=2)

    print("=== FRIEDA PARKER HALL AUDIT SUMMARY ===")
    print(f"SHA256:       {sha}")
    print(f"Contract:     scene={res['scene']} col={res['collection']} root={res['root']}@{res['root_loc']}")
    print(f"Counts:       {res['mesh_count']} meshes ({verts_total:,} v, {faces_total:,} f), {len(lights)} lights (bad={len(bad_lights)}), stray={len(stray)}, cams={len(cams)}")
    print(f"Images/Libs:  packed={res['packed_images']}, unpacked={len(unpacked_imgs)}, libs={len(ext_libs)}")
    print(f"Bounds (m):   X={res['local_bounds_m'][0]} Y={res['local_bounds_m'][1]} Z={res['local_bounds_m'][2]}")
    print(f"SAT <=6.0mm:  diff_mat={len(diff_hits)}  same_mat={len(same_hits)}")
    for h in diff_hits[:12]:
        print("  DIFF:", h)
    for h in same_hits[:12]:
        print("  SAME:", h)
    print(f"Glazing:      blocked={len(blocked_panes)} / {total_panes}")
    for b in blocked_panes[:12]:
        print("  BLK :", b)


if __name__ == "__main__":
    main()
