import bpy, bmesh, hashlib, json, math, os, sys
from collections import Counter, defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_PATH = os.path.abspath("modular/buildings/massing_hampton_hall_of_civil_engineering_hamp_9715f0e.blend")
OUT_JSON = os.path.abspath("audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/revision_r05/sat_audit_r05.json")
EXPECTED_COL = "Asset_massing_hampton_hall_of_civil_engineering_hamp_9715f0e"


def poly2d_overlap(verts_a, verts_b, n):
    ref = Vector((1.0, 0.0, 0.0)) if abs(n.x) < 0.9 else Vector((0.0, 1.0, 0.0))
    u = n.cross(ref).normalized()
    v = n.cross(u).normalized()
    pa = [(p.dot(u), p.dot(v)) for p in verts_a]
    pb = [(p.dot(u), p.dot(v)) for p in verts_b]
    for poly in (pa, pb):
        m = len(poly)
        for i in range(m):
            x0, y0 = poly[i]
            x1, y1 = poly[(i + 1) % m]
            ex, ey = x1 - x0, y1 - y0
            ln = math.hypot(ex, ey)
            if ln < 1e-8:
                continue
            ax, ay = -ey / ln, ex / ln
            amin = min(x * ax + y * ay for x, y in pa)
            amax = max(x * ax + y * ay for x, y in pa)
            bmin = min(x * ax + y * ay for x, y in pb)
            bmax = max(x * ax + y * ay for x, y in pb)
            if amax <= bmin + 1e-3 or bmax <= amin + 1e-3:
                return False
    return True


def main():
    with open(ASSET_PATH, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    col = bpy.data.collections.get(EXPECTED_COL)
    objs = list(col.all_objects) if col else []
    leaked = [o.name for o in bpy.data.objects if o not in objs]

    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        for corner in o.bound_box:
            wc = mw @ Vector(corner)
            for k in range(3):
                mn[k] = min(mn[k], wc[k])
                mx[k] = max(mx[k], wc[k])

    total_verts = total_faces = mesh_count = light_count = 0
    visible_lights = []
    other_types = []
    for o in objs:
        if o.type == "LIGHT":
            light_count += 1
            if getattr(o, "visible_camera", True) or getattr(o, "visible_glossy", True):
                visible_lights.append(o.name)
        elif o.type == "MESH":
            mesh_count += 1
            total_verts += len(o.data.vertices)
            total_faces += len(o.data.polygons)
        else:
            other_types.append(f"{o.name}:{o.type}")

    packed_images = sorted([img.name for img in bpy.data.images if img.packed_file is not None])
    unpacked_images = [img.name for img in bpy.data.images if img.source == "FILE" and img.packed_file is None]
    libraries = [lib.filepath for lib in bpy.data.libraries]

    # Exact 2D SAT coplanar overlap check
    faces = []
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else "None" for m in o.data.materials]
        for p in o.data.polygons:
            if p.area < 0.05:
                continue
            verts = [mw @ o.data.vertices[vi].co for vi in p.vertices]
            c = mw @ p.center
            n = (nm @ p.normal).normalized()
            xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
            mname = mats[p.material_index] if p.material_index < len(mats) else "None"
            faces.append((o.name, p.index, mname, c, n, verts, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))))

    grid = defaultdict(list)
    for i, f in enumerate(faces):
        bb = f[6]
        x0, x1 = int(math.floor(bb[0] / 3.0)), int(math.floor(bb[1] / 3.0))
        y0, y1 = int(math.floor(bb[2] / 3.0)), int(math.floor(bb[3] / 3.0))
        z0, z1 = int(math.floor(bb[4] / 3.0)), int(math.floor(bb[5] / 3.0))
        if (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1) > 150:
            continue
        for gx in range(x0, x1 + 1):
            for gy in range(y0, y1 + 1):
                for gz in range(z0, z1 + 1):
                    grid[(gx, gy, gz)].append(i)

    seen = set()
    true_diff_pairs = Counter()
    true_diff_samples = []
    for idxs in grid.values():
        if len(idxs) < 2 or len(idxs) > 80:
            continue
        for a in range(len(idxs)):
            i = idxs[a]; fi = faces[i]
            for b in range(a + 1, len(idxs)):
                j = idxs[b]
                if (i, j) in seen:
                    continue
                seen.add((i, j))
                fj = faces[j]
                if fi[2] == fj[2]:
                    continue
                if fi[4].dot(fj[4]) < 0.999:
                    continue
                dplane = abs((fj[3] - fi[3]).dot(fi[4]))
                if dplane > 0.002:
                    continue
                if poly2d_overlap(fi[5], fj[5], fi[4]):
                    key = tuple(sorted([f"{fi[0]}:{fi[2]}", f"{fj[0]}:{fj[2]}"]))
                    true_diff_pairs[f"{key[0]} vs {key[1]}"] += 1
                    if len(true_diff_samples) < 20:
                        true_diff_samples.append({
                            "a": f"{fi[0]}:{fi[2]}", "b": f"{fj[0]}:{fj[2]}",
                            "plane_dist": round(dplane, 5),
                            "center_a": [round(v, 3) for v in fi[3]],
                        })

    # Glazing obstruction raycast (same exact logic as verifier!)
    ext_wall_bm = bmesh.new()
    glass_polys = []
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        mats = [m.name if m else "" for m in o.data.materials]
        has_glass = any("glass" in m.lower() or "glaz" in m.lower() for m in mats)
        is_opaque_struct = any(k in o.name.lower() for k in ("wall", "slab", "floor", "brick", "partition", "core", "masonry", "shell", "roof", "plaster", "interior", "ext"))
        bm_tmp = bmesh.new()
        bm_tmp.from_mesh(o.data)
        bm_tmp.transform(mw)
        bm_tmp.faces.ensure_lookup_table()
        if has_glass:
            for f in bm_tmp.faces:
                mname = mats[f.material_index] if f.material_index < len(mats) else ""
                if ("glass" in mname.lower() or "glaz" in mname.lower()) and f.calc_area() > 0.15 and abs(f.normal.z) < 0.3:
                    glass_polys.append((o.name, f.index, f.calc_center_median().copy(), f.normal.copy(), f.calc_area(), mname))
        if is_opaque_struct and not ("glass" in o.name.lower() or "railing" in o.name.lower() or "window" in o.name.lower()):
            del_f = [f for f in bm_tmp.faces if "glass" in (mats[f.material_index] if f.material_index < len(mats) else "").lower()]
            if del_f:
                bmesh.ops.delete(bm_tmp, geom=del_f, context="FACES")
            me_tmp = bpy.data.meshes.new("_tmp_w")
            bm_tmp.to_mesh(me_tmp)
            ext_wall_bm.from_mesh(me_tmp)
            bpy.data.meshes.remove(me_tmp)
        bm_tmp.free()

    bvh_w = BVHTree.FromBMesh(ext_wall_bm)
    ext_wall_bm.free()

    blocked = []
    for oname, fidx, c, n, area, mname in glass_polys:
        for sign in (1.0, -1.0):
            hit, hn, hidx, dist = bvh_w.ray_cast(c + n * (sign * 0.03), n * sign, 0.25)
            if hit is not None:
                blocked.append({
                    "obj": oname, "face": fidx, "mat": mname, "area": round(area, 3),
                    "center": [round(v, 3) for v in c], "dir_sign": sign,
                    "hit_dist": round(dist, 4),
                })

    report = {
        "asset_sha256": digest,
        "expected_collection": EXPECTED_COL,
        "collection_found": col is not None,
        "object_count": len(objs),
        "mesh_count": mesh_count,
        "light_count": light_count,
        "visible_lights": visible_lights,
        "leaked_objects": leaked,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "bounds_min": [round(v, 4) for v in mn],
        "bounds_max": [round(v, 4) for v in mx],
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "packed_images": packed_images,
        "unpacked_external_images": unpacked_images,
        "external_libraries": libraries,
        "true_2d_diff_mat_coplanar_total": sum(true_diff_pairs.values()),
        "true_2d_diff_mat_coplanar_top": dict(true_diff_pairs.most_common(15)),
        "true_2d_diff_mat_samples": true_diff_samples,
        "glazing_checked": len(glass_polys),
        "blocked_glazing_count": len(blocked),
        "blocked_glazing_sample": blocked[:15],
    }
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps({
        "sha256": digest,
        "objects": len(objs),
        "meshes": mesh_count,
        "lights": light_count,
        "vis_lights": len(visible_lights),
        "leaked": len(leaked),
        "verts": total_verts,
        "faces": total_faces,
        "packed_imgs": len(packed_images),
        "packed_names": packed_images,
        "unpacked_imgs": len(unpacked_images),
        "coplanar_2d": report["true_2d_diff_mat_coplanar_total"],
        "coplanar_top": report["true_2d_diff_mat_coplanar_top"],
        "glazing_checked": len(glass_polys),
        "blocked_glazing": len(blocked),
    }, indent=2))


if __name__ == "__main__":
    main()
