"""Independent verifier geometry, GIS, portability, and clipping inspector for Stone Hall (r02)."""
import os
import sys
import json
import math
import hashlib
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_PATH = "modular/buildings/massing_stone_hall_ston_d3f479a.blend"
BASELINE_PATH = "audit/massing_stone_hall_ston_d3f479a/second_pass/baseline/massing_stone_hall_ston_d3f479a_baseline.blend"
GIS_PATH = "audit/massing_stone_hall_ston_d3f479a/sources/purdue_building_gis_fid240_ston_4326.json"
OUT_JSON = "audit/massing_stone_hall_ston_d3f479a/second_pass/review_r02/geometry_inspection.json"
EXPECTED_COL = "Asset_massing_stone_hall_ston_d3f479a"

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def lonlat_to_campus(lon, lat):
    x = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274))
    y = (lat - 40.4274) * 111040.0
    return (x, y)

def get_world_bbox(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        if o.type not in {"MESH", "CURVE", "FONT"}:
            continue
        oe = o.evaluated_get(dg)
        for c in oe.bound_box:
            w = oe.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
    return mn, mx

def main():
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    digest = sha256(ASSET_PATH)

    # Load GIS polygon
    gis_data = json.load(open(GIS_PATH))
    ring_ll = gis_data["features"][0]["geometry"]["rings"][0]
    gis_xy = [lonlat_to_campus(lon, lat) for lon, lat in ring_ll[:-1]]
    gis_xs = [p[0] for p in gis_xy]
    gis_ys = [p[1] for p in gis_xy]

    # Open saved asset
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET_PATH))
    sc = bpy.context.scene
    col = bpy.data.collections.get(EXPECTED_COL)
    all_cols = [c.name for c in bpy.data.collections]
    objs = list(col.all_objects) if col else []

    mn, mx = get_world_bbox(objs)

    # Per-object stats
    obj_info = {}
    total_verts = 0
    total_faces = 0
    non_manifold_summary = {}
    for o in objs:
        if o.type != "MESH":
            obj_info[o.name] = {"type": o.type}
            continue
        bmn, bmx = get_world_bbox([o])
        mats = [m.name if m else None for m in o.data.materials]
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        obj_info[o.name] = {
            "type": o.type,
            "verts": len(o.data.vertices),
            "faces": len(o.data.polygons),
            "bounds_min": [round(v, 4) for v in bmn],
            "bounds_max": [round(v, 4) for v in bmx],
            "size": [round(bmx[i] - bmn[i], 4) for i in range(3)],
            "materials": mats,
            "modifiers": [m.name for m in o.modifiers],
            "location": [round(v, 4) for v in o.location],
            "rotation_deg": [round(math.degrees(v), 4) for v in o.rotation_euler],
            "scale": [round(v, 4) for v in o.scale],
        }

    # Check external dependencies
    unpacked_images = []
    for img in bpy.data.images:
        if img.source == "FILE" and img.packed_file is None:
            unpacked_images.append({"name": img.name, "filepath": img.filepath})
    libraries = [lib.filepath for lib in bpy.data.libraries]
    texts = [t.name for t in bpy.data.texts]

    # Check structural masonry footprint against GIS vertices
    masonry = bpy.data.objects.get("STON_Exterior_Masonry")
    gis_vertex_errors = []
    if masonry and masonry.type == "MESH":
        mat_w = masonry.matrix_world
        # Collect XY of exterior masonry verts between Z=1.5 and Z=10.5
        wall_xy = []
        for v in masonry.data.vertices:
            w = mat_w @ v.co
            if 1.0 <= w.z <= 10.5:
                wall_xy.append((w.x, w.y))
        for idx, (gx, gy) in enumerate(gis_xy):
            best = min(math.hypot(wx - gx, wy - gy) for wx, wy in wall_xy)
            gis_vertex_errors.append({"vertex": idx, "gis_xy": [round(gx, 3), round(gy, 3)], "nearest_wall_m": round(best, 4)})

    # Check coplanar overlapping faces (potential z-fighting) across all mesh objects
    # Build face list with centroid, normal, area, object name
    # Specifically check pairs of faces from different or same objects with nearly identical plane and overlapping bboxes
    dg = bpy.context.evaluated_depsgraph_get()
    bm_all = bmesh.new()
    obj_face_ranges = []
    face_meta = []
    for o in objs:
        if o.type != "MESH":
            continue
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        me.transform(oe.matrix_world)
        start = len(face_meta)
        for p in me.polygons:
            if p.area < 1e-4:
                continue
            verts = [me.vertices[vi].co.copy() for vi in p.vertices]
            c = p.center.copy()
            n = p.normal.copy()
            xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
            face_meta.append((o.name, p.index, c, n, p.area, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)), p.material_index))
        oe.to_mesh_clear()

    # Spatial hash by rounded centroid (0.5m cells) to detect coplanar overlapping faces (distance < 0.003m)
    from collections import defaultdict
    grid = defaultdict(list)
    for i, fm in enumerate(face_meta):
        c = fm[2]
        # Only check larger faces (>0.05 m2) to keep fast and focus on real visible z-fighting
        if fm[4] < 0.05:
            continue
        bb = fm[5]
        x0, x1 = int(math.floor(bb[0] / 2.0)), int(math.floor(bb[1] / 2.0))
        y0, y1 = int(math.floor(bb[2] / 2.0)), int(math.floor(bb[3] / 2.0))
        z0, z1 = int(math.floor(bb[4] / 2.0)), int(math.floor(bb[5] / 2.0))
        # cap cell expansion
        if (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1) > 200:
            continue
        for gx in range(x0, x1 + 1):
            for gy in range(y0, y1 + 1):
                for gz in range(z0, z1 + 1):
                    grid[(gx, gy, gz)].append(i)

    seen_pairs = set()
    zfight_hits = []
    for cell, idxs in grid.items():
        if len(idxs) < 2 or len(idxs) > 80:
            continue
        for a_pos in range(len(idxs)):
            i = idxs[a_pos]
            fi = face_meta[i]
            for b_pos in range(a_pos + 1, len(idxs)):
                j = idxs[b_pos]
                if (i, j) in seen_pairs:
                    continue
                seen_pairs.add((i, j))
                fj = face_meta[j]
                # Parallel normals (same direction or opposite? z-fighting happens when same direction OR very close coplanar)
                dot = fi[3].dot(fj[3])
                if abs(dot) < 0.999:
                    continue
                # Plane distance
                dplane = abs((fj[2] - fi[2]).dot(fi[3]))
                if dplane > 0.0025:
                    continue
                # BBox overlap in all 3 axes (with margin for coplanar)
                bi, bj = fi[5], fj[5]
                ox = min(bi[1], bj[1]) - max(bi[0], bj[0])
                oy = min(bi[3], bj[3]) - max(bi[2], bj[2])
                oz = min(bi[5], bj[5]) - max(bi[4], bj[4])
                # Two dimensions must genuinely overlap (> 0.05m)
                overlaps = sorted([ox, oy, oz], reverse=True)
                if overlaps[0] > 0.05 and overlaps[1] > 0.05:
                    # Ignore same-object backfaces if opposite normals (thin double-sided pane) unless identical normal
                    if fi[0] == fj[0] and dot < 0:
                        continue
                    # Ignore thin glass pane front/back
                    if "Glazing" in fi[0] and "Glazing" in fj[0]:
                        continue
                    zfight_hits.append({
                        "obj_a": fi[0], "face_a": fi[1], "area_a": round(fi[4], 3),
                        "obj_b": fj[0], "face_b": fj[1], "area_b": round(fj[4], 3),
                        "dot": round(dot, 4), "plane_dist_m": round(dplane, 5),
                        "center_a": [round(v, 3) for v in fi[2]],
                        "center_b": [round(v, 3) for v in fj[2]],
                        "overlap_dims": [round(v, 3) for v in overlaps[:2]],
                    })

    # Raycast through EVERY glazing polygon to check if masonry or interior wall/slab blocks the window!
    glaz = bpy.data.objects.get("STON_Windows_Glazing")
    blocker_names = ["STON_Exterior_Masonry", "STON_Interior_Slabs_Walls", "STON_Exterior_Limestone_Trim"]
    blocker_bvhs = {}
    for bname in blocker_names:
        bo = bpy.data.objects.get(bname)
        if bo and bo.type == "MESH":
            bm = bmesh.new()
            bm.from_mesh(bo.data)
            bm.transform(bo.matrix_world)
            blocker_bvhs[bname] = BVHTree.FromBMesh(bm)
            bm.free()

    blocked_windows = []
    total_glaz_checked = 0
    if glaz and glaz.type == "MESH":
        mw = glaz.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        for p in glaz.data.polygons:
            if p.area < 0.08:
                continue
            c = mw @ p.center
            n = (nm @ p.normal).normalized()
            # Only check near-vertical glazing (windows/doors)
            if abs(n.z) > 0.3:
                continue
            total_glaz_checked += 1
            # Cast short rays from c +/- 0.02m out to 0.45m in both directions
            for sign in (1.0, -1.0):
                origin = c + n * (sign * 0.02)
                direction = n * sign
                for bname, bvh in blocker_bvhs.items():
                    hit, hn, idx, dist = bvh.ray_cast(origin, direction, 0.35)
                    if hit is not None:
                        blocked_windows.append({
                            "glaz_face": p.index,
                            "glaz_center": [round(v, 3) for v in c],
                            "glaz_area": round(p.area, 3),
                            "dir_sign": sign,
                            "blocker": bname,
                            "hit_dist_m": round(dist, 4),
                            "hit_loc": [round(v, 3) for v in hit],
                        })

    # Inspect floor slab Z levels in STON_Interior_Slabs_Walls
    slab_zs = defaultdict(float)
    slabs_obj = bpy.data.objects.get("STON_Interior_Slabs_Walls")
    if slabs_obj and slabs_obj.type == "MESH":
        mw = slabs_obj.matrix_world
        for p in slabs_obj.data.polygons:
            if abs(p.normal.z) > 0.95 and p.area > 0.5:
                z = round((mw @ p.center).z, 3)
                slab_zs[z] += p.area
    slab_levels = sorted([(z, round(area, 2)) for z, area in slab_zs.items() if area > 5.0])

    # Inspect materials & shader nodes
    mat_report = {}
    for m in bpy.data.materials:
        info = {"use_nodes": m.use_nodes, "users": m.users}
        if m.use_nodes and m.node_tree:
            bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf:
                bc = bsdf.inputs["Base Color"]
                info["base_color"] = [round(v, 3) for v in bc.default_value] if not bc.is_linked else "linked_procedural"
                info["roughness"] = round(bsdf.inputs["Roughness"].default_value, 3) if not bsdf.inputs["Roughness"].is_linked else "linked"
                info["metallic"] = round(bsdf.inputs["Metallic"].default_value, 3) if not bsdf.inputs["Metallic"].is_linked else "linked"
                if "Alpha" in bsdf.inputs:
                    info["alpha"] = round(bsdf.inputs["Alpha"].default_value, 3)
                if "Transmission Weight" in bsdf.inputs:
                    info["transmission"] = round(bsdf.inputs["Transmission Weight"].default_value, 3)
            emiss = [n for n in m.node_tree.nodes if n.type == "EMISSION"]
            if emiss:
                info["emission_strength"] = round(emiss[0].inputs["Strength"].default_value, 2)
        mat_report[m.name] = info

    report = {
        "asset_path": ASSET_PATH,
        "asset_sha256": digest,
        "expected_collection": EXPECTED_COL,
        "collection_found": col is not None,
        "all_collections": all_cols,
        "object_count": len(objs),
        "total_verts": total_verts,
        "total_faces": total_faces,
        "bounds_min": [round(v, 4) for v in mn],
        "bounds_max": [round(v, 4) for v in mx],
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "gis_bbox": {
            "x": [round(min(gis_xs), 3), round(max(gis_xs), 3)],
            "y": [round(min(gis_ys), 3), round(max(gis_ys), 3)],
        },
        "gis_vertex_errors": gis_vertex_errors,
        "max_gis_vertex_error_m": max((e["nearest_wall_m"] for e in gis_vertex_errors), default=None),
        "unpacked_external_images": unpacked_images,
        "external_libraries": libraries,
        "embedded_texts": texts,
        "slab_levels_z_and_area_m2": slab_levels,
        "zfight_candidate_count": len(zfight_hits),
        "zfight_sample": zfight_hits[:40],
        "glazing_checked": total_glaz_checked,
        "blocked_glazing_count": len(blocked_windows),
        "blocked_glazing_sample": blocked_windows[:40],
        "objects": obj_info,
        "materials": mat_report,
    }
    with open(OUT_JSON, "w") as f:
        json.dump(report, f, indent=2)
    print("SHA256:", digest)
    print("Collection found:", col is not None, "Objects:", len(objs))
    print("Bounds:", [round(v, 3) for v in mn], "to", [round(v, 3) for v in mx])
    print("Max GIS wall vertex error (m):", report["max_gis_vertex_error_m"])
    print("Slab levels:", slab_levels)
    print("Z-fight candidates:", len(zfight_hits))
    print("Glazing checked:", total_glaz_checked, "Blocked glazing hits:", len(blocked_windows))

if __name__ == "__main__":
    main()
