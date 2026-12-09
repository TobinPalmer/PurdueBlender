"""Strict fresh-open technical + SAT coplanar + glazing blockage auditor for Rank 181 Hull AAMB Complex (r02)."""
from __future__ import annotations
import hashlib, json, math
from collections import defaultdict
from pathlib import Path
import bpy
from mathutils import Vector

ASSET_ID = "massing_hull_all_american_marching_band_complex_665bcb7"
ROOT_DIR = Path(__file__).resolve().parents[4]
BLEND_PATH = ROOT_DIR / "modular" / "buildings" / f"{ASSET_ID}.blend"
OUT_JSON = Path(__file__).resolve().parents[1] / "r02" / "fresh_open_check.json"
OUT_JSON.parent.mkdir(parents=True, exist_ok=True)


def clip_poly_2d(subj, clip):
    out = list(subj)
    for i in range(len(clip)):
        if not out:
            return []
        a, b = clip[i], clip[(i + 1) % len(clip)]
        abx, aby = b[0] - a[0], b[1] - a[1]
        inp = out
        out = []
        s = inp[-1]
        s_in = abx * (s[1] - a[1]) - aby * (s[0] - a[0]) >= -1e-7
        for e in inp:
            e_in = abx * (e[1] - a[1]) - aby * (e[0] - a[0]) >= -1e-7
            if e_in:
                if not s_in:
                    dx, dy = e[0] - s[0], e[1] - s[1]
                    den = abx * dy - aby * dx
                    if abs(den) > 1e-12:
                        t = (abx * (a[1] - s[1]) - aby * (a[0] - s[0])) / den
                        out.append((s[0] + t * dx, s[1] + t * dy))
                out.append(e)
            elif s_in:
                dx, dy = e[0] - s[0], e[1] - s[1]
                den = abx * dy - aby * dx
                if abs(den) > 1e-12:
                    t = (abx * (a[1] - s[1]) - aby * (a[0] - s[0])) / den
                    out.append((s[0] + t * dx, s[1] + t * dy))
            s, s_in = e, e_in
    return out


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    return 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))))


def ensure_ccw(pts):
    a2 = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return list(reversed(pts)) if a2 < 0 else list(pts)


def run_audit():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    sha = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
    scene = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")

    col_objs = set(col.all_objects) if col else set()
    leaked = [o.name for o in bpy.data.objects if o not in col_objs]
    cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [o.name for o in bpy.data.objects if o.type == "FONT"]
    lights = [o for o in col_objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if (o.visible_camera or o.visible_glossy or o.visible_transmission)]
    packed = sum(1 for im in bpy.data.images if im.packed_file is not None)
    unpacked = [im.name for im in bpy.data.images if im.packed_file is None]
    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    # Collect world-space (local-frame) faces & bounds
    bmin = [1e9, 1e9, 1e9]
    bmax = [-1e9, -1e9, -1e9]
    all_faces = []
    glass_faces = []
    deps = bpy.context.evaluated_depsgraph_get()

    for o in col_objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        me = o.data
        wvs = [mw @ v.co for v in me.vertices]
        for v in wvs:
            for k in range(3):
                bmin[k] = min(bmin[k], v[k])
                bmax[k] = max(bmax[k], v[k])
        for p in me.polygons:
            pts = [wvs[vi] for vi in p.vertices]
            if len(pts) < 3:
                continue
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            if n.length < 1e-6:
                continue
            n.normalize()
            mat = me.materials[p.material_index].name if p.material_index < len(me.materials) and me.materials[p.material_index] else "NONE"
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            all_faces.append((o.name, mat, n, pts, c))
            if "Glass_Exterior" in mat or "Glass_Frosted" in mat:
                glass_faces.append((o.name, mat, n, c))

    # Strict 2D-clipped SAT coplanar overlap audit (same-facing coplanar within 2mm, overlap area > 0.0005 m2)
    buckets = defaultdict(list)
    for idx, (oname, mat, n, pts, c) in enumerate(all_faces):
        nk = (round(n.x, 2), round(n.y, 2), round(n.z, 2))
        d = n.dot(pts[0])
        dk = int(round(d / 0.003))
        for off in (-1, 0, 1):
            buckets[(nk, dk + off)].append(idx)

    diff_ov, same_ov = [], []
    seen_pairs = set()
    for idxs in buckets.values():
        if len(idxs) < 2:
            continue
        for i in range(len(idxs)):
            a = idxs[i]
            oa, ma, na, pa, _ = all_faces[a]
            da = na.dot(pa[0])
            # Local 2D basis on plane
            ref = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
            bx = na.cross(ref).normalized()
            by = na.cross(bx).normalized()
            a2d = ensure_ccw([(p.dot(bx), p.dot(by)) for p in pa])
            ax0, ax1 = min(p[0] for p in a2d), max(p[0] for p in a2d)
            ay0, ay1 = min(p[1] for p in a2d), max(p[1] for p in a2d)
            for j in range(i + 1, len(idxs)):
                b = idxs[j]
                pk = (a, b) if a < b else (b, a)
                if pk in seen_pairs:
                    continue
                ob, mb, nb, pb, _ = all_faces[b]
                if na.dot(nb) < 0.995:
                    continue
                if abs(da - na.dot(pb[0])) > 0.0025:
                    continue
                b2d = ensure_ccw([(p.dot(bx), p.dot(by)) for p in pb])
                if max(p[0] for p in b2d) <= ax0 + 1e-4 or min(p[0] for p in b2d) >= ax1 - 1e-4:
                    continue
                if max(p[1] for p in b2d) <= ay0 + 1e-4 or min(p[1] for p in b2d) >= ay1 - 1e-4:
                    continue
                seen_pairs.add(pk)
                inter = clip_poly_2d(a2d, b2d)
                area = poly_area_2d(inter)
                if area > 0.0005:
                    rec = {"a": f"{oa}:{ma}", "b": f"{ob}:{mb}", "area_m2": round(area, 5)}
                    (same_ov if ma == mb else diff_ov).append(rec)

    # Exterior glazing blockage raycast (0.04m..0.55m outward & inward from glass centroid)
    blocked = []
    for oname, mat, n, c in glass_faces:
        for sgn, tag in ((+1.0, "out"), (-1.0, "in")):
            hit, loc, hn, fi, ho, _ = scene.ray_cast(deps, c + n * (0.04 * sgn), n * sgn, distance=0.50)
            if hit and ho is not None:
                hmat = ho.data.materials[ho.data.polygons[fi].material_index].name if fi < len(ho.data.polygons) and ho.data.materials else ""
                if "Glass" not in hmat:
                    blocked.append({"glass": f"{oname}:{mat}", "dir": tag, "hit": f"{ho.name}:{hmat}", "dist": round((loc - c).length, 3)})

    res = {
        "sha256": sha,
        "scene": scene.name,
        "collection": col.name if col else None,
        "root": root.name if root else None,
        "objects_in_collection": len(col_objs),
        "meshes": sum(1 for o in col_objs if o.type == "MESH"),
        "lights": len(lights),
        "bad_visible_lights": bad_lights,
        "leaked_objects": leaked,
        "cameras": cameras,
        "fonts": fonts,
        "packed_images": packed,
        "unpacked_images": len(unpacked),
        "external_libs": len(ext_libs),
        "bounds_local_min": [round(x, 4) for x in bmin],
        "bounds_local_max": [round(x, 4) for x in bmax],
        "size_m": [round(bmax[k] - bmin[k], 4) for k in range(3)],
        "total_faces": len(all_faces),
        "diff_mat_coplanar_overlaps": len(diff_ov),
        "same_mat_coplanar_overlaps": len(same_ov),
        "diff_samples": diff_ov[:10],
        "same_samples": same_ov[:10],
        "glass_faces_checked": len(glass_faces),
        "blocked_glass_count": len(blocked),
        "blocked_samples": blocked[:10],
    }
    OUT_JSON.write_text(json.dumps(res, indent=2))
    print("FRESH_OPEN_CHECK_HULL_R02_DONE:", json.dumps(res, indent=2))


if __name__ == "__main__":
    run_audit()
