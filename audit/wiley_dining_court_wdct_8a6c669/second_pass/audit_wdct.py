"""Strict reopened technical audit for Wiley Dining Court (WDCT) second pass."""
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET = Path("modular/buildings/massing_wiley_dining_court_wdct_8a6c669.blend")
OUT_JSON = Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else Path("audit/massing_wiley_dining_court_wdct_8a6c669/second_pass/revision_r01/reopen_verification.json")


def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        x1, y1 = p1; x2, y2 = p2; x3, y3 = a; x4, y4 = b
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(den) < 1e-12:
            return p1
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))

    out = list(subject)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp = out
        out = []
        if not inp:
            return []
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


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return abs(a) * 0.5


def run_audit():
    sha = hashlib.sha256(ASSET.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(ASSET.resolve()))

    scene = bpy.context.scene
    col = bpy.data.collections.get("Asset_massing_wiley_dining_court_wdct_8a6c669")
    assert col is not None, "Missing Asset_massing_wiley_dining_court_wdct_8a6c669 collection!"
    col_objs = set(col.objects)
    leaked = [o.name for o in bpy.data.objects if o not in col_objs]
    cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    lights = [o for o in col.objects if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if (o.visible_camera or o.visible_glossy or o.visible_transmission)]
    meshes = [o for o in col.objects if o.type == "MESH"]

    packed_imgs = sorted([im.name for im in bpy.data.images if im.packed_file is not None])
    unpacked_imgs = sorted([im.name for im in bpy.data.images if im.packed_file is None])
    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    # Collect world-space polygons + bounds
    bmin = Vector((1e9, 1e9, 1e9))
    bmax = Vector((-1e9, -1e9, -1e9))
    total_v, total_f = 0, 0
    polys = []  # (obj_name, mat_name, pts_3d, nrm, center, area, aabb_min, aabb_max)
    bvh_verts, bvh_faces = [], []
    glass_polys = []

    for ob in meshes:
        mw = ob.matrix_world
        me = ob.data
        total_v += len(me.vertices)
        total_f += len(me.polygons)
        wverts = [mw @ v.co for v in me.vertices]
        for wv in wverts:
            bmin.x = min(bmin.x, wv.x); bmin.y = min(bmin.y, wv.y); bmin.z = min(bmin.z, wv.z)
            bmax.x = max(bmax.x, wv.x); bmax.y = max(bmax.y, wv.y); bmax.z = max(bmax.z, wv.z)

        is_glass_obj = ("Glass" in ob.name)
        v_off = len(bvh_verts)
        if not is_glass_obj:
            bvh_verts.extend(wverts)

        for p in me.polygons:
            pts = [wverts[vi] for vi in p.vertices]
            if len(pts) < 3:
                continue
            mat_name = me.materials[p.material_index].name if p.material_index < len(me.materials) and me.materials[p.material_index] else "NONE"
            nrm = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            if nrm.length < 1e-8:
                continue
            nrm.normalize()
            area = p.area
            ctr = sum(pts, Vector((0, 0, 0))) / len(pts)
            pmin = Vector((min(v.x for v in pts), min(v.y for v in pts), min(v.z for v in pts)))
            pmax = Vector((max(v.x for v in pts), max(v.y for v in pts), max(v.z for v in pts)))
            if is_glass_obj and "Ext_Glass" in ob.name:
                glass_polys.append((ob.name, pts, nrm, ctr))
            else:
                if not is_glass_obj:
                    for i in range(1, len(p.vertices) - 1):
                        bvh_faces.append((v_off + p.vertices[0], v_off + p.vertices[i], v_off + p.vertices[i + 1]))
            if area >= 0.005:
                polys.append((ob.name, mat_name, pts, nrm, ctr, area, pmin, pmax))

    # Exact 2D-clipped SAT at <= 6.0 mm (both diff-material and same-material, incl. intra-object!)
    # Spatial hash by quantized normal direction (same-facing only: dot > 0.9985 -> ~3.1 deg)
    buckets = defaultdict(list)
    for idx, rec in enumerate(polys):
        nrm = rec[3]
        key = (round(nrm.x * 20), round(nrm.y * 20), round(nrm.z * 20))
        buckets[key].append(idx)

    diff_overlaps = []
    same_overlaps = []
    diff_groups = defaultdict(int)
    diff_samples = defaultdict(list)

    for key, idxs in buckets.items():
        # Spatial grid along plane normal distance d = nrm.dot(ctr) (10 mm bins -> check neighbor bins)
        nbins = defaultdict(list)
        ref_n = polys[idxs[0]][3]
        for idx in idxs:
            d = ref_n.dot(polys[idx][4])
            nbins[int(math.floor(d / 0.010))].append(idx)
        checked = set()
        for b, b_idxs in nbins.items():
            cand = b_idxs + nbins.get(b + 1, [])
            for i_pos in range(len(b_idxs)):
                i = b_idxs[i_pos]
                o1, m1, pts1, n1, c1, a1, min1, max1 = polys[i]
                # Skip downward-facing grade bottom faces at Z <= 0.01
                if n1.z < -0.95 and c1.z < 0.02:
                    continue
                for j in cand:
                    if j == i:
                        continue
                    pair = (i, j) if i < j else (j, i)
                    if pair in checked:
                        continue
                    checked.add(pair)
                    o2, m2, pts2, n2, c2, a2, min2, max2 = polys[j]
                    if n1.dot(n2) < 0.9985:
                        continue
                    if abs(n1.dot(c2 - c1)) > 0.0062:
                        continue
                    # Quick AABB overlap check (padded by 6.1 mm)
                    if (max1.x + 0.0065 < min2.x or max2.x + 0.0065 < min1.x or
                        max1.y + 0.0065 < min2.y or max2.y + 0.0065 < min1.y or
                        max1.z + 0.0065 < min2.z or max2.z + 0.0065 < min1.z):
                        continue
                    # Project onto 2D plane of n1
                    ref = Vector((0, 0, 1)) if abs(n1.z) < 0.9 else Vector((1, 0, 0))
                    u = n1.cross(ref).normalized()
                    v = n1.cross(u).normalized()
                    p2d_1 = [(u.dot(p - c1), v.dot(p - c1)) for p in pts1]
                    p2d_2 = [(u.dot(p - c1), v.dot(p - c1)) for p in pts2]
                    # Ensure CCW winding in 2D
                    def ensure_ccw(pp):
                        s = sum(pp[k][0] * pp[(k + 1) % len(pp)][1] - pp[(k + 1) % len(pp)][0] * pp[k][1] for k in range(len(pp)))
                        return pp if s >= 0 else list(reversed(pp))
                    ov = clip_poly_2d(ensure_ccw(p2d_1), ensure_ccw(p2d_2))
                    oa = poly_area_2d(ov)
                    if oa >= 0.005:
                        sep_mm = round(abs(n1.dot(c2 - c1)) * 1000.0, 2)
                        rec_ov = {
                            "obj1": o1, "mat1": m1, "obj2": o2, "mat2": m2,
                            "area_m2": round(oa, 4), "sep_mm": sep_mm,
                            "pos": [round(c1.x, 2), round(c1.y, 2), round(c1.z, 2)],
                            "nrm": [round(n1.x, 2), round(n1.y, 2), round(n1.z, 2)],
                        }
                        if m1 != m2:
                            diff_overlaps.append(rec_ov)
                            gk = f"{o1} ({m1}) vs {o2} ({m2})"
                            diff_groups[gk] += 1
                            if len(diff_samples[gk]) < 3:
                                diff_samples[gk].append(rec_ov)
                        else:
                            same_overlaps.append(rec_ov)

    # 4-Quadrant Interior Raycast Glazing Blockage Test (<= 0.45 m behind exterior glass!)
    bvh = BVHTree.FromPolygons(bvh_verts, bvh_faces)
    blocked = []
    for (gobj, gpts, gnrm, gctr) in glass_polys:
        # Inward direction is -gnrm; check 4 quadrant points (50% from center toward each vertex)
        hits = 0
        min_d = 999.0
        for p in gpts[:4]:
            q = gctr.lerp(p, 0.5)
            loc, _, _, dist = bvh.ray_cast(q - gnrm * 0.04, -gnrm, 0.45)
            if loc is not None:
                hits += 1
                min_d = min(min_d, dist + 0.04)
        if hits >= 2:
            blocked.append({
                "obj": gobj, "pos": [round(gctr.x, 2), round(gctr.y, 2), round(gctr.z, 2)],
                "nrm": [round(gnrm.x, 2), round(gnrm.y, 2), round(gnrm.z, 2)],
                "blocked_quads": hits, "min_dist_m": round(min_d, 3),
            })

    report = {
        "asset": str(ASSET),
        "sha256": sha,
        "scene": scene.name,
        "collection": col.name,
        "total_objects": len(col.objects),
        "mesh_objects": len(meshes),
        "light_objects": len(lights),
        "leaked_objects": leaked,
        "cameras": cameras,
        "bad_visible_lights": bad_lights,
        "packed_images": packed_imgs,
        "unpacked_images": unpacked_imgs,
        "external_libraries": ext_libs,
        "total_verts": total_v,
        "total_faces": total_f,
        "bounds_min": [round(bmin.x, 4), round(bmin.y, 4), round(bmin.z, 4)],
        "bounds_max": [round(bmax.x, 4), round(bmax.y, 4), round(bmax.z, 4)],
        "visible_true_2d_sat_diff_overlaps": len(diff_overlaps),
        "visible_true_2d_sat_same_overlaps": len(same_overlaps),
        "exterior_glass_panes_checked": len(glass_polys),
        "blocked_glazing_count": len(blocked),
        "blocked_glazing_samples": blocked[:10],
        "diff_group_counts": dict(diff_groups),
        "diff_group_samples": dict(diff_samples),
        "same_overlap_samples": same_overlaps[:15],
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    run_audit()
