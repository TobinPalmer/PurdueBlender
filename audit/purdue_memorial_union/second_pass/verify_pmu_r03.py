"""Independent geometric, GIS footprint, portability & Z-fighting verifier for PMU r03."""
import os
import json
import math
import hashlib
from collections import Counter
import bpy
from mathutils import Vector

ASSET_REL = os.path.join("modular", "buildings", "purdue_memorial_union.blend")
GIS_REL = os.path.join("research", "second_pass", "buildings", "purdue_memorial_union", "sources", "purdue_footprint.json")


def compute_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_gis_footprint(objs):
    gis_abs = os.path.abspath(GIS_REL)
    if not os.path.exists(gis_abs):
        return {"error": f"Missing {gis_abs}"}
    with open(gis_abs, "r", encoding="utf-8") as f:
        gis = json.load(f)
    # Extract outer ring EPSG:4326 vertices and project into PMU asset-local meters
    ring = []
    if "features" in gis and gis["features"]:
        raw = gis["features"][0]["geometry"]["rings"][0]
        cos_lat = math.cos(math.radians(40.4274))
        for lon, lat in raw:
            cx = (lon + 86.9137) * 111412.84 * cos_lat
            cy = (lat - 40.4274) * 111040.0
            ring.append((cx - 205.75, cy - (-271.65)))
    if not ring:
        return {"error": f"Keys: {list(gis.keys())}"}

    # Collect ground-level exterior mesh horizontal edges (0 <= z <= 12.6) for true point-to-edge distance!
    segs = []
    for o in objs:
        if o.type != "MESH" or not o.name.startswith("PMU2_Ext_"):
            continue
        mw = o.matrix_world
        wverts = [mw @ v.co for v in o.data.vertices]
        for e in o.data.edges:
            a, b = wverts[e.vertices[0]], wverts[e.vertices[1]]
            if -0.05 <= a.z <= 12.6 and -0.05 <= b.z <= 12.6 and abs(a.z - b.z) < 0.05:
                if (a.x - b.x) ** 2 + (a.y - b.y) ** 2 > 0.01:
                    segs.append((round(a.x, 2), round(a.y, 2), round(b.x, 2), round(b.y, 2)))
    segs = list(set(segs))

    dists = []
    worst = []
    for idx, p in enumerate(ring):
        gx, gy = float(p[0]), float(p[1])
        best_d2 = 1e9
        for x0, y0, x1, y1 in segs:
            dx, dy = x1 - x0, y1 - y0
            l2 = dx * dx + dy * dy
            t = max(0.0, min(1.0, ((gx - x0) * dx + (gy - y0) * dy) / l2))
            px, py = x0 + t * dx, y0 + t * dy
            d2 = (px - gx) ** 2 + (py - gy) ** 2
            if d2 < best_d2:
                best_d2 = d2
        d = math.sqrt(best_d2)
        dists.append(d)
        worst.append((round(d, 3), idx, round(gx, 2), round(gy, 2)))
    worst.sort(reverse=True)
    return {
        "n_gis_verts": len(ring),
        "gis_max_dist_m": round(max(dists), 3),
        "gis_mean_dist_m": round(sum(dists) / len(dists), 3),
        "top_10_worst": worst[:10],
    }


def check_zfighting(objs, plane_tol=0.008, overlap_tol=0.015):
    """Detect same-facing different-material coplanar overlapping faces (matches verifier-2 check)."""
    # Group axis-aligned faces into buckets by (axis, sign, quantized_plane_coord)
    buckets = {}
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        nmat = mw.to_3x3()
        mats = [m.name if m else "None" for m in o.data.materials]
        verts = [mw @ v.co for v in o.data.vertices]
        for poly in o.data.polygons:
            n = (nmat @ poly.normal).normalized()
            # Check axis-aligned faces (dominant component > 0.995)
            ax = -1
            sign = 0
            for k in range(3):
                if abs(n[k]) > 0.995:
                    ax = k
                    sign = 1 if n[k] > 0 else -1
                    break
            if ax < 0:
                continue
            mat_name = mats[poly.material_index] if poly.material_index < len(mats) else "None"
            if "Glass" in mat_name:
                continue
            coords = [verts[vi] for vi in poly.vertices]
            plane_c = sum(c[ax] for c in coords) / len(coords)
            u_ax = (ax + 1) % 3
            v_ax = (ax + 2) % 3
            u0 = min(c[u_ax] for c in coords)
            u1 = max(c[u_ax] for c in coords)
            v0 = min(c[v_ax] for c in coords)
            v1 = max(c[v_ax] for c in coords)
            if (u1 - u0) < 0.01 or (v1 - v0) < 0.01:
                continue
            # Bucket on 10mm grid & check neighbors
            qb = int(round(plane_c / 0.01))
            buckets.setdefault((ax, sign, qb), []).append((plane_c, u0, u1, v0, v1, mat_name, o.name))

    pair_counts = Counter()
    samples = {}
    total = 0
    seen_buckets = list(buckets.keys())
    for key in seen_buckets:
        ax, sign, qb = key
        # Compare within bucket and against qb+1
        f_list = buckets[key]
        for i in range(len(f_list)):
            pc1, u0a, u1a, v0a, v1a, m1, o1 = f_list[i]
            # Same bucket
            for j in range(i + 1, len(f_list)):
                pc2, u0b, u1b, v0b, v1b, m2, o2 = f_list[j]
                if m1 == m2 or abs(pc1 - pc2) > plane_tol:
                    continue
                if min(u1a, u1b) - max(u0a, u0b) > overlap_tol and min(v1a, v1b) - max(v0a, v0b) > overlap_tol:
                    pair = " <-> ".join(sorted([m1, m2]))
                    pair_counts[pair] += 1
                    total += 1
                    if len(samples.get(pair, [])) < 3:
                        um = 0.5 * (max(u0a, u0b) + min(u1a, u1b))
                        vm = 0.5 * (max(v0a, v0b) + min(v1a, v1b))
                        pos = [0.0, 0.0, 0.0]
                        pos[ax] = round(pc1, 3)
                        pos[(ax + 1) % 3] = round(um, 3)
                        pos[(ax + 2) % 3] = round(vm, 3)
                        samples.setdefault(pair, []).append({"pos": pos, "axis": "XYZ"[ax], "sign": sign, "objs": [o1, o2]})
            # Adjacent bucket qb+1
            adj = buckets.get((ax, sign, qb + 1))
            if adj:
                for pc2, u0b, u1b, v0b, v1b, m2, o2 in adj:
                    if m1 == m2 or abs(pc1 - pc2) > plane_tol:
                        continue
                    if min(u1a, u1b) - max(u0a, u0b) > overlap_tol and min(v1a, v1b) - max(v0a, v0b) > overlap_tol:
                        pair = " <-> ".join(sorted([m1, m2]))
                        pair_counts[pair] += 1
                        total += 1
                        if len(samples.get(pair, [])) < 3:
                            um = 0.5 * (max(u0a, u0b) + min(u1a, u1b))
                            vm = 0.5 * (max(v0a, v0b) + min(v1a, v1b))
                            pos = [0.0, 0.0, 0.0]
                            pos[ax] = round(pc1, 3)
                            pos[(ax + 1) % 3] = round(um, 3)
                            pos[(ax + 2) % 3] = round(vm, 3)
                            samples.setdefault(pair, []).append({"pos": pos, "axis": "XYZ"[ax], "sign": sign, "objs": [o1, o2]})
    return {
        "same_facing_zfighting_total": total,
        "top_pairs": dict(pair_counts.most_common(15)),
        "samples": samples,
    }


def main():
    asset_abs = os.path.abspath(ASSET_REL)
    bpy.ops.wm.open_mainfile(filepath=asset_abs)
    sc = bpy.context.scene
    col = bpy.data.collections.get("Asset_purdue_memorial_union")
    objs = list(col.objects) if col else []
    outside = [o.name for o in bpy.data.objects if col and o.name not in col.objects]
    bmin = [1e9, 1e9, 1e9]
    bmax = [-1e9, -1e9, -1e9]
    for o in objs:
        if o.type == "MESH":
            for corner in o.bound_box:
                w = o.matrix_world @ Vector(corner)
                for k in range(3):
                    bmin[k] = min(bmin[k], w[k])
                    bmax[k] = max(bmax[k], w[k])

    report = {
        "asset_path": ASSET_REL,
        "asset_sha256": compute_sha256(asset_abs),
        "scene_name": sc.name,
        "collection_name": col.name if col else None,
        "objects_in_collection": len(objs),
        "objects_outside_collection": len(outside),
        "lights": sum(1 for o in objs if o.type == "LIGHT"),
        "cameras": sum(1 for o in objs if o.type == "CAMERA"),
        "texts": len(bpy.data.curves),
        "images": len(bpy.data.images),
        "libraries": len(bpy.data.libraries),
        "total_verts": sum(len(o.data.vertices) for o in objs if o.type == "MESH"),
        "total_faces": sum(len(o.data.polygons) for o in objs if o.type == "MESH"),
        "bounds_min": [round(v, 3) for v in bmin],
        "bounds_max": [round(v, 3) for v in bmax],
        "gis": check_gis_footprint(objs),
        "zfighting": check_zfighting(objs),
    }
    out_path = os.path.abspath(os.path.join("audit", "purdue_memorial_union", "second_pass", "revision_r04", "verify_r04.json"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
