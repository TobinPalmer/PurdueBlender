import bpy
import os
import json
import math
import hashlib
from collections import defaultdict
from mathutils import Vector

BLEND_PATH = "modular/buildings/massing_islamic_societyof_greater_lafayette_0130012.blend"
OUT_JSON = "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/audit_r02.json"
COLLECTION_NAME = "Asset_massing_islamic_societyof_greater_lafayette_0130012"
SCENE_NAME = "Building_massing_islamic_societyof_greater_lafayette_0130012"

# Exact Sutherland-Hodgman 2D polygon clipping for SAT coplanar overlap detection
def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        denom = dx1 * dy2 - dy1 * dx2
        if abs(denom) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / denom
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    output = list(subject)
    if not output:
        return []
    n = len(clip)
    for i in range(n):
        a = clip[i]
        b = clip[(i + 1) % n]
        inp = output
        output = []
        if not inp:
            break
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

def poly_area_2d(poly):
    if len(poly) < 3:
        return 0.0
    a = 0.0
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)

def ensure_ccw(poly):
    a = 0.0
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    if a < 0:
        return list(reversed(poly))
    return poly

def build_plane_basis(n):
    ref = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    t1 = n.cross(ref).normalized()
    t2 = n.cross(t1).normalized()
    return t1, t2

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    col = bpy.data.collections.get(COLLECTION_NAME)

    report = {
        "blend_path": BLEND_PATH,
        "sha256": sha256_file(BLEND_PATH),
        "scene_name": scene.name,
        "scene_name_ok": scene.name == SCENE_NAME,
        "collection_exists": col is not None,
    }

    all_objs = list(bpy.data.objects)
    col_objs = list(col.all_objects) if col else []
    leaked_objs = [o.name for o in all_objs if o not in col_objs]
    cameras = [o.name for o in all_objs if o.type == "CAMERA"]
    meshes = [o for o in col_objs if o.type == "MESH"]
    lights = [o for o in col_objs if o.type == "LIGHT"]

    bad_lights = []
    for l in lights:
        vc = getattr(l, "visible_camera", True)
        vg = getattr(l, "visible_glossy", True)
        vt = getattr(l, "visible_transmission", True)
        if vc or vg or vt:
            bad_lights.append({
                "name": l.name,
                "visible_camera": vc,
                "visible_glossy": vg,
                "visible_transmission": vt,
            })

    unpacked_images = []
    packed_images = []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        if img.packed_file is None:
            unpacked_images.append(img.name)
        else:
            packed_images.append({"name": img.name, "size": list(img.size)})

    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    # World bounds
    xs, ys, zs = [], [], []
    total_verts = 0
    total_faces = 0
    for obj in meshes:
        total_verts += len(obj.data.vertices)
        total_faces += len(obj.data.polygons)
        mw = obj.matrix_world
        for v in obj.data.vertices:
            w = mw @ v.co
            xs.append(w.x)
            ys.append(w.y)
            zs.append(w.z)

    bounds = {
        "x": [round(min(xs), 4), round(max(xs), 4)],
        "y": [round(min(ys), 4), round(max(ys), 4)],
        "z": [round(min(zs), 4), round(max(zs), 4)],
    } if xs else {}

    # Exact 2D-clipped SAT coplanar overlap audit (diff material AND same material)
    # Collect all world-space triangles/polygons
    faces = []
    for obj in meshes:
        mw = obj.matrix_world
        mats = [m.name if m else "NONE" for m in obj.data.materials]
        verts = [mw @ v.co for v in obj.data.vertices]
        for poly in obj.data.polygons:
            if poly.area < 1e-6:
                continue
            pts = [verts[idx] for idx in poly.vertices]
            # compute world normal
            e1 = pts[1] - pts[0]
            e2 = pts[2] - pts[0]
            n = e1.cross(e2)
            if n.length < 1e-9:
                continue
            n.normalize()
            # canonical normal direction so opposing coplanar faces are also checked!
            d = n.dot(pts[0])
            # bounding box
            min_p = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            max_p = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            mat_name = mats[poly.material_index] if poly.material_index < len(mats) else "NONE"
            faces.append({
                "obj": obj.name,
                "mat": mat_name,
                "pts": pts,
                "n": n,
                "d": d,
                "min": min_p,
                "max": max_p,
                "poly_idx": poly.index,
            })

    # Bucket faces by quantized canonical normal (2 deg bins)
    def canonical_n(n):
        # flip so first nonzero component is positive
        if abs(n.x) > 1e-4:
            return n if n.x > 0 else -n
        if abs(n.y) > 1e-4:
            return n if n.y > 0 else -n
        return n if n.z >= 0 else -n

    buckets = defaultdict(list)
    for idx, f in enumerate(faces):
        cn = canonical_n(f["n"])
        key = (round(cn.x * 25), round(cn.y * 25), round(cn.z * 25))
        buckets[key].append((idx, cn))

    diff_mat_overlaps = []
    same_mat_overlaps = []
    PLANE_TOL = 0.0055  # stricter than verifier's 5.0mm threshold!
    AREA_TOL = 0.001

    for key, items in buckets.items():
        m = len(items)
        if m < 2:
            continue
        # sort by plane offset along canonical normal of bucket
        cn_ref = items[0][1]
        entries = []
        for idx, cn in items:
            f = faces[idx]
            offset = cn_ref.dot(f["pts"][0])
            entries.append((offset, idx))
        entries.sort(key=lambda x: x[0])

        for i in range(m):
            off_i, idx_i = entries[i]
            fi = faces[idx_i]
            for j in range(i + 1, m):
                off_j, idx_j = entries[j]
                if off_j - off_i > 0.015:
                    break
                fj = faces[idx_j]
                # Normal alignment check (parallel or anti-parallel within ~1.5 deg)
                dot_n = abs(fi["n"].dot(fj["n"]))
                if dot_n < 0.9995:
                    continue
                # True perpendicular distance from fj centroid to fi plane
                cj = sum(fj["pts"], Vector((0, 0, 0))) / len(fj["pts"])
                pdist = abs(fi["n"].dot(cj - fi["pts"][0]))
                if pdist > PLANE_TOL:
                    continue
                # 3D AABB quick reject
                if (fi["max"].x + PLANE_TOL < fj["min"].x or fj["max"].x + PLANE_TOL < fi["min"].x or
                    fi["max"].y + PLANE_TOL < fj["min"].y or fj["max"].y + PLANE_TOL < fi["min"].y or
                    fi["max"].z + PLANE_TOL < fj["min"].z or fj["max"].z + PLANE_TOL < fi["min"].z):
                    continue
                # Project to 2D and clip
                t1, t2 = build_plane_basis(fi["n"])
                origin = fi["pts"][0]
                poly_i = ensure_ccw([(t1.dot(p - origin), t2.dot(p - origin)) for p in fi["pts"]])
                poly_j = ensure_ccw([(t1.dot(p - origin), t2.dot(p - origin)) for p in fj["pts"]])
                clipped = clip_poly_2d(poly_i, poly_j)
                area = poly_area_2d(clipped)
                if area >= AREA_TOL:
                    same_dir = fi["n"].dot(fj["n"]) > 0
                    # convert cj to UVZ
                    OX, OY = -441.815911, -224.345195
                    UX, UY = 0.999556, -0.029810
                    VX, VY = 0.029810, 0.999556
                    dx, dy = cj.x - OX, cj.y - OY
                    uu = dx * UX + dy * UY
                    vv = dx * VX + dy * VY
                    rec = {
                        "obj1": fi["obj"],
                        "mat1": fi["mat"],
                        "obj2": fj["obj"],
                        "mat2": fj["mat"],
                        "same_dir": same_dir,
                        "pdist": round(pdist, 5),
                        "area": round(area, 4),
                        "uvz": [round(uu, 3), round(vv, 3), round(cj.z, 3)],
                        "n": [round(fi["n"].x, 2), round(fi["n"].y, 2), round(fi["n"].z, 2)],
                    }
                    if fi["mat"] != fj["mat"]:
                        diff_mat_overlaps.append(rec)
                    else:
                        same_mat_overlaps.append(rec)

    # Check blocked glazing (raycast inward and outward from every ISGL_Glass face center)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    blocked_glazing = []
    glass_faces = [f for f in faces if f["mat"] == "ISGL_Glass"]
    for gf in glass_faces:
        c = sum(gf["pts"], Vector((0, 0, 0))) / len(gf["pts"])
        n = gf["n"]
        # check 0.02..0.18 m on both sides for non-glass solid wall blocking it
        hit_pos, loc_p, _, _, obj_p, _ = scene.ray_cast(depsgraph, c + n * 0.015, n, distance=0.18)
        hit_neg, loc_n, _, _, obj_n, _ = scene.ray_cast(depsgraph, c - n * 0.015, -n, distance=0.18)
        # Note: a window pane in a recessed wall shouldn't have solid wall blocking BOTH sides or immediately covering its center
        if hit_pos and hit_neg:
            # check if both hits are solid wall materials (not frame/glass)
            blocked_glazing.append({
                "obj": gf["obj"],
                "center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                "hit_pos": obj_p.name if obj_p else None,
                "hit_neg": obj_n.name if obj_n else None,
            })

    report.update({
        "object_count": len(col_objs),
        "mesh_count": len(meshes),
        "light_count": len(lights),
        "total_verts": total_verts,
        "total_faces": total_faces,
        "leaked_objects": leaked_objs,
        "cameras": cameras,
        "bad_visible_lights": bad_lights,
        "packed_images": packed_images,
        "unpacked_images": unpacked_images,
        "external_libraries": ext_libs,
        "world_bounds_m": bounds,
        "z_min_zero_ok": abs(bounds["z"][0]) < 1e-4 if bounds else False,
        "diff_mat_sat_overlap_count": len(diff_mat_overlaps),
        "same_mat_sat_overlap_count": len(same_mat_overlaps),
        "diff_mat_sat_overlaps_sample": diff_mat_overlaps[:40],
        "same_mat_sat_overlaps_sample": same_mat_overlaps[:25],
        "glass_face_count": len(glass_faces),
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_sample": blocked_glazing[:15],
    })

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print("=== ISGL AUDIT SUMMARY ===")
    print(f"SHA-256: {report['sha256']}")
    print(f"Scene OK: {report['scene_name_ok']} ({report['scene_name']})")
    print(f"Collection OK: {report['collection_exists']} | Objs={report['object_count']} (Meshes={report['mesh_count']}, Lights={report['light_count']})")
    print(f"Verts={total_verts}, Faces={total_faces}")
    print(f"Leaked={len(leaked_objs)}, Cameras={len(cameras)}, BadLights={len(bad_lights)}, UnpackedImgs={len(unpacked_images)}, ExtLibs={len(ext_libs)}")
    print(f"PackedImgs={[p['name'] for p in packed_images]}")
    print(f"Bounds={bounds} | Z_min_ok={report['z_min_zero_ok']}")
    print(f"SAT diff-mat overlaps: {len(diff_mat_overlaps)} (same_dir={sum(1 for x in diff_mat_overlaps if x['same_dir'])}) | same-mat overlaps: {len(same_mat_overlaps)}")
    if diff_mat_overlaps:
        groups = defaultdict(list)
        for o in diff_mat_overlaps:
            k = (o["obj1"], o["obj2"], o["same_dir"], round(o["uvz"][2], 2))
            groups[k].append(o)
        print(f"Grouped diff-mat overlaps ({len(groups)} groups):")
        for k, vals in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            ex = vals[0]
            print(f"  [{len(vals):2d}x] {k[0]} vs {k[1]} same_dir={k[2]} pdist={ex['pdist']} area={ex['area']} uvz={ex['uvz']} n={ex['n']}")
    if same_mat_overlaps:
        print("Top same-mat overlaps:")
        for o in same_mat_overlaps[:15]:
            print("  ", o)
    print(f"Glass faces={len(glass_faces)} | Blocked glazing={len(blocked_glazing)}")
    if blocked_glazing:
        for b in blocked_glazing[:10]:
            print("  BLOCKED:", b)

if __name__ == "__main__":
    main()
