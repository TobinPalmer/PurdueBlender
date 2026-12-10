#!/usr/bin/env python3
"""Independent Blender 5.3.1 Forensic Audit + 7 Cycles Metal GPU Probes — R224 Zundo Family Dentistry review_r01."""

import bpy
import bmesh
import hashlib
import json
import math
import os
import time
from collections import defaultdict, deque
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BASE = "/Users/tobin/Documents/Code/Blender/PurdueMap"
BID = "zundo_family_dentistry"
MANIFEST_ID = "massing_zundo_family_dentistry_f840e2b"
BLEND_PATH = os.path.join(BASE, "modular", "buildings", f"{BID}.blend")
OUT_DIR = os.path.join(BASE, "audit", BID, "second_pass", "review_r01")
RENDER_DIR = os.path.join(OUT_DIR, "renders")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")
os.makedirs(RENDER_DIR, exist_ok=True)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-12

    def intersect(p1, p2, a, b):
        dc = (a[0] - b[0], a[1] - b[1])
        dp = (p1[0] - p2[0], p1[1] - p2[1])
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        denom = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(denom) < 1e-15:
            return p2
        return ((n1 * dp[0] - n2 * dc[0]) / denom, (n1 * dp[1] - n2 * dc[1]) / denom)

    out = list(subject)
    if not out:
        return []
    a = clip[-1]
    for b in clip:
        inp = out
        out = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(intersect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(intersect(s, e, a, b))
            s = e
        a = b
    return out


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    s = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        s += x1 * y2 - x2 * y1
    return 0.5 * abs(s)


def ccw_tri_2d(tri):
    (x1, y1), (x2, y2), (x3, y3) = tri
    if (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1) < 0:
        return [tri[0], tri[2], tri[1]]
    return list(tri)


def run_sat_audit(mesh_objs, tol_mm_list=(4.0, 6.0)):
    tris = []
    for obj in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        mats = obj.data.materials
        for f in bm.faces:
            area = f.calc_area()
            if area < 1e-7:
                continue
            n = f.normal.normalized()
            pts = [v.co.copy() for v in f.verts]
            d = n.dot(pts[0])
            xs = [p.x for p in pts]
            ys = [p.y for p in pts]
            zs = [p.z for p in pts]
            mat_name = mats[f.material_index].name if (0 <= f.material_index < len(mats) and mats[f.material_index]) else "NONE"
            tris.append((obj.name, mat_name, n, d, pts, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))))
        bm.free()

    # Bucket by canonical plane normal (unsigned) and d bin
    max_tol = max(tol_mm_list) / 1000.0
    buckets = defaultdict(list)
    for idx, t in enumerate(tris):
        n = t[2]
        # Canonicalize normal sign for bucketing
        sign = 1.0
        if abs(n.x) > 1e-4:
            sign = 1.0 if n.x > 0 else -1.0
        elif abs(n.y) > 1e-4:
            sign = 1.0 if n.y > 0 else -1.0
        else:
            sign = 1.0 if n.z >= 0 else -1.0
        cn = n * sign
        cd = t[3] * sign
        qnx = int(round(cn.x * 40))
        qny = int(round(cn.y * 40))
        qnz = int(round(cn.z * 40))
        qd = int(math.floor(cd / (max_tol * 1.5)))
        for d_off in (0, 1):
            buckets[(qnx, qny, qnz, qd + d_off)].append(idx)

    seen_pairs = set()
    res = {f"{int(tm)}mm": {"diff_mat_same_normal": 0, "cross_obj_same_mat_same_normal": 0, "same_obj_same_mat_same_normal": 0, "samples": []} for tm in tol_mm_list}

    for _, idxs in buckets.items():
        if len(idxs) < 2:
            continue
        idxs.sort(key=lambda i: tris[i][5][0])
        for a_pos in range(len(idxs)):
            i = idxs[a_pos]
            oa, ma, na, da, pa, bba = tris[i]
            for b_pos in range(a_pos + 1, len(idxs)):
                j = idxs[b_pos]
                ob, mb, nb, db, pb, bbb = tris[j]
                if bbb[0] > bba[1] + max_tol:
                    break
                if bbb[2] > bba[3] + max_tol or bbb[3] < bba[2] - max_tol:
                    continue
                if bbb[4] > bba[5] + max_tol or bbb[5] < bba[4] - max_tol:
                    continue
                key = (i, j) if i < j else (j, i)
                if key in seen_pairs:
                    continue
                seen_pairs.add(key)

                dot = na.dot(nb)
                if dot < 0.994:
                    continue
                dist = abs(da - db)
                if dist > max_tol:
                    continue

                # Build orthonormal 2D basis
                ref = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
                u = na.cross(ref).normalized()
                v = na.cross(u).normalized()
                t1 = ccw_tri_2d([(p.dot(u), p.dot(v)) for p in pa])
                t2 = ccw_tri_2d([(p.dot(u), p.dot(v)) for p in pb])
                clipped = clip_poly_2d(t1, t2)
                ov_area = poly_area_2d(clipped)
                if ov_area < 1e-5:  # 0.1 cm^2
                    continue

                if ma != mb:
                    cat = "diff_mat_same_normal"
                elif oa != ob:
                    cat = "cross_obj_same_mat_same_normal"
                else:
                    cat = "same_obj_same_mat_same_normal"

                for tm in tol_mm_list:
                    if dist <= tm / 1000.0:
                        d_entry = res[f"{int(tm)}mm"]
                        d_entry[cat] += 1
                        if len(d_entry["samples"]) < 15:
                            d_entry["samples"].append({
                                "cat": cat,
                                "obj_a": oa,
                                "mat_a": ma,
                                "obj_b": ob,
                                "mat_b": mb,
                                "dist_mm": round(dist * 1000.0, 2),
                                "area_cm2": round(ov_area * 10000.0, 2),
                                "center": [round((pa[0].x + pa[1].x + pa[2].x) / 3.0, 3),
                                           round((pa[0].y + pa[1].y + pa[2].y) / 3.0, 3),
                                           round((pa[0].z + pa[1].z + pa[2].z) / 3.0, 3)],
                            })
    return len(tris), res


def run_islands_audit(mesh_objs):
    islands = []
    non_manifold_edges = 0
    smooth_gt65_edges = 0
    inverted_shells = []

    for obj in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        bm.verts.ensure_lookup_table()

        for e in bm.edges:
            if not e.is_manifold:
                non_manifold_edges += 1
            elif len(e.link_faces) == 2 and e.smooth:
                f0, f1 = e.link_faces[0], e.link_faces[1]
                if f0.smooth and f1.smooth:
                    ang = math.degrees(f0.normal.angle(f1.normal, 0.0))
                    if ang > 65.0:
                        smooth_gt65_edges += 1

        visited = set()
        for f in bm.faces:
            if f.index in visited:
                continue
            comp_faces = []
            q = deque([f])
            visited.add(f.index)
            while q:
                cur = q.popleft()
                comp_faces.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            q.append(nf)

            # Check closedness & centroid-referenced signed volume
            edge_counts = defaultdict(int)
            verts_set = set()
            for cf in comp_faces:
                for e in cf.edges:
                    edge_counts[e.index] += 1
                for v in cf.verts:
                    verts_set.add(v.index)

            is_closed = all(cnt == 2 for cnt in edge_counts.values())
            v_list = [bm.verts[vi].co.copy() for vi in verts_set]
            xs = [v.x for v in v_list]
            ys = [v.y for v in v_list]
            zs = [v.z for v in v_list]
            bb = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
            c_pt = Vector(((bb[0] + bb[1]) * 0.5, (bb[2] + bb[3]) * 0.5, (bb[4] + bb[5]) * 0.5))

            if is_closed:
                vol = 0.0
                for cf in comp_faces:
                    v0 = cf.verts[0].co - c_pt
                    for k in range(1, len(cf.verts) - 1):
                        v1 = cf.verts[k].co - c_pt
                        v2 = cf.verts[k + 1].co - c_pt
                        vol += v0.dot(v1.cross(v2)) / 6.0
                if vol < -1e-7:
                    inverted_shells.append({"obj": obj.name, "vol": round(vol, 6), "center": [round(c_pt.x, 3), round(c_pt.y, 3), round(c_pt.z, 3)]})

            # Build BVHTree + dense surface sample points for BFS floating
            local_v_map = {}
            local_verts = []
            local_polys = []
            sample_pts = []
            for cf in comp_faces:
                f_idx = []
                for v in cf.verts:
                    if v.index not in local_v_map:
                        local_v_map[v.index] = len(local_verts)
                        local_verts.append(v.co.copy())
                    f_idx.append(local_v_map[v.index])
                for k in range(1, len(f_idx) - 1):
                    local_polys.append((f_idx[0], f_idx[k], f_idx[k + 1]))
                sample_pts.append(cf.calc_center_median())
                for v in cf.verts:
                    sample_pts.append(v.co.copy())
                for e in cf.edges:
                    sample_pts.append((e.verts[0].co + e.verts[1].co) * 0.5)

            bvh = BVHTree.FromPolygons(local_verts, local_polys)
            islands.append({
                "obj": obj.name,
                "bb": bb,
                "center": c_pt,
                "bvh": bvh,
                "samples": sample_pts[:180] if len(sample_pts) > 180 else sample_pts,
                "closed": is_closed,
            })
        bm.free()

    # Exact symmetric surface-to-surface BVH BFS floating check at 18mm & 25mm
    floating_results = {}
    for tol_mm in (18.0, 25.0):
        tol = tol_mm / 1000.0
        n = len(islands)
        grounded = [False] * n
        q = deque()
        for i, isl in enumerate(islands):
            if isl["bb"][4] <= 0.12:
                grounded[i] = True
                q.append(i)

        # Build spatial grid on XY (cell 1.0m)
        grid = defaultdict(list)
        for i, isl in enumerate(islands):
            bb = isl["bb"]
            gx0 = int(math.floor((bb[0] - tol) / 1.0))
            gx1 = int(math.floor((bb[1] + tol) / 1.0))
            gy0 = int(math.floor((bb[2] - tol) / 1.0))
            gy1 = int(math.floor((bb[3] + tol) / 1.0))
            for gx in range(gx0, gx1 + 1):
                for gy in range(gy0, gy1 + 1):
                    grid[(gx, gy)].append(i)

        def islands_touch(a, b):
            ba, bb = a["bb"], b["bb"]
            if (ba[1] + tol < bb[0] or bb[1] + tol < ba[0] or
                ba[3] + tol < bb[2] or bb[3] + tol < ba[2] or
                ba[5] + tol < bb[4] or bb[5] + tol < ba[4]):
                return False
            if a["bvh"].overlap(b["bvh"]):
                return True
            for pt in a["samples"]:
                _, _, _, d = b["bvh"].find_nearest(pt, tol)
                if d is not None and d <= tol:
                    return True
            for pt in b["samples"]:
                _, _, _, d = a["bvh"].find_nearest(pt, tol)
                if d is not None and d <= tol:
                    return True
            return False

        while q:
            u = q.popleft()
            bu = islands[u]["bb"]
            gx0 = int(math.floor((bu[0] - tol) / 1.0))
            gx1 = int(math.floor((bu[1] + tol) / 1.0))
            gy0 = int(math.floor((bu[2] - tol) / 1.0))
            gy1 = int(math.floor((bu[3] + tol) / 1.0))
            cand = set()
            for gx in range(gx0, gx1 + 1):
                for gy in range(gy0, gy1 + 1):
                    cand.update(grid[(gx, gy)])
            for v in cand:
                if grounded[v]:
                    continue
                if islands_touch(islands[u], islands[v]):
                    grounded[v] = True
                    q.append(v)

        floats = []
        for i, g in enumerate(grounded):
            if not g:
                bb = islands[i]["bb"]
                floats.append({
                    "obj": islands[i]["obj"],
                    "min_z": round(bb[4], 4),
                    "center": [round(islands[i]["center"].x, 3), round(islands[i]["center"].y, 3), round(islands[i]["center"].z, 3)],
                })
        floating_results[f"{int(tol_mm)}mm_ground_12cm"] = {
            "total_islands": n,
            "grounded_count": n - len(floats),
            "floating_count": len(floats),
            "samples": floats[:15],
        }

    return {
        "non_manifold_edges": non_manifold_edges,
        "smooth_gt65_edges": smooth_gt65_edges,
        "total_closed_shells": sum(1 for x in islands if x["closed"]),
        "inverted_count": len(inverted_shells),
        "inverted_samples": inverted_shells[:10],
        "floating": floating_results,
    }


def run_glazing_and_sky_audit(mesh_objs):
    # Build combined BVH of non-glazing opaque geometry for sky leaks and glazing blocking
    opaque_verts = []
    opaque_polys = []
    opaque_names = []
    glaze_faces = []

    for obj in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        mats = obj.data.materials
        is_glaze_obj = "Glazing" in obj.name
        v_offset = len(opaque_verts)
        if not is_glaze_obj:
            for v in bm.verts:
                opaque_verts.append(v.co.copy())
            for f in bm.faces:
                mat_name = mats[f.material_index].name if (0 <= f.material_index < len(mats) and mats[f.material_index]) else ""
                if "Glass" in mat_name or "Glazing" in mat_name:
                    continue
                idxs = [v.index + v_offset for v in f.verts]
                for k in range(1, len(idxs) - 1):
                    opaque_polys.append((idxs[0], idxs[k], idxs[k + 1]))
                    opaque_names.append(obj.name)
        else:
            for f in bm.faces:
                if f.calc_area() < 0.04:
                    continue
                mat_name = mats[f.material_index].name if (0 <= f.material_index < len(mats) and mats[f.material_index]) else ""
                glaze_faces.append((obj.name, mat_name, f.calc_center_median(), f.normal.normalized()))
        bm.free()

    bvh_opaque = BVHTree.FromPolygons(opaque_verts, opaque_polys)

    # Check non-frosted glazing faces: ray 0.40m in both normal directions must not hit opaque wall within 0.02..0.38m
    blocked = []
    frosted_count = 0
    clear_count = 0
    for oname, mname, c, n in glaze_faces:
        if "Frost" in mname or "frost" in mname:
            frosted_count += 1
            continue
        clear_count += 1
        h1 = bvh_opaque.ray_cast(c + n * 0.02, n, 0.35)
        h2 = bvh_opaque.ray_cast(c - n * 0.02, -n, 0.35)
        if h1[0] is not None and h2[0] is not None:
            blocked.append({
                "mat": mname,
                "center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                "hit_pos_m": round(h1[3], 3),
                "hit_neg_m": round(h2[3], 3),
            })

    # Interior sky-leak audit across all 11 zones at Z=1.55m shooting 36 upward hemisphere rays
    zones = {
        "101_reception": Vector((6.0, 0.8, 1.55)),
        "100H_corridor_mid": Vector((-0.2, 0.0, 1.55)),
        "100H_corridor_south": Vector((-0.2, -9.0, 1.55)),
        "100H_corridor_north": Vector((-0.2, 8.0, 1.55)),
        "102_sterilization": Vector((2.1, -1.4, 1.55)),
        "103_cbct_xray": Vector((2.1, 3.3, 1.55)),
        "104_ada_restroom": Vector((2.1, -6.1, 1.55)),
        "105_mech_compressor": Vector((2.1, -10.2, 1.55)),
        "106_op1": Vector((-3.6, -10.2, 1.55)),
        "107_op2": Vector((-3.6, -6.2, 1.55)),
        "108_op3": Vector((-3.6, -2.1, 1.55)),
        "109_op4": Vector((-3.6, 1.8, 1.55)),
        "110_consult": Vector((-3.6, 5.7, 1.55)),
        "111_doctors_office": Vector((-3.6, 9.8, 1.55)),
        "112_staff_breakroom": Vector((2.1, 8.7, 1.55)),
    }
    sky_leaks = []
    for zname, pt in zones.items():
        for elev_deg in (25, 50, 75, 88):
            el = math.radians(elev_deg)
            for az_deg in range(0, 360, 40):
                az = math.radians(az_deg)
                dvec = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
                hit = bvh_opaque.ray_cast(pt, dvec, 40.0)
                if hit[0] is None:
                    sky_leaks.append({"zone": zname, "elev": elev_deg, "az": az_deg})

    return {
        "clear_glazing_faces_checked": clear_count,
        "frosted_glazing_faces": frosted_count,
        "blocked_glazing_count": len(blocked),
        "blocked_glazing_samples": blocked[:10],
        "sky_leak_zones_checked": len(zones),
        "sky_leaks_count": len(sky_leaks),
        "sky_leak_samples": sky_leaks[:10],
    }


def setup_render(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    gpu_ok = False
    for dev in prefs.devices:
        if dev.type == "METAL":
            dev.use = True
            gpu_ok = True
        else:
            dev.use = False
    scene.cycles.device = "GPU" if gpu_ok else "CPU"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"

    world = bpy.data.worlds.new("VerifierWorld")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(135.0)
    bg.inputs["Strength"].default_value = 0.85
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Add temporary ground plane for exterior probes
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=80.0)
    me = bpy.data.meshes.new("_VerifierGround")
    bm.to_mesh(me)
    bm.free()
    gobj = bpy.data.objects.new("_VerifierGround", me)
    gobj.location = (0.0, 0.0, -0.002)
    scene.collection.objects.link(gobj)
    gmat = bpy.data.materials.new("_VerifierGroundMat")
    bsdf = gmat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.38, 0.37, 0.35, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(gmat)

    return gpu_ok, sky, bg


def render_probe(scene, cam_obj, filename, loc, target, lens=28.0, exposure=0.0):
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 250.0
    scene.view_settings.exposure = exposure
    out_path = os.path.join(RENDER_DIR, filename)
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered {filename}")


def main():
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene

    sha = sha256_file(BLEND_PATH)
    size_bytes = os.path.getsize(BLEND_PATH)
    mesh_objs = [o for o in scene.objects if o.type == "MESH"]
    light_objs = [o for o in scene.objects if o.type == "LIGHT"]

    # Contract & hygiene
    cols = [c.name for c in scene.collection.children]
    sole_col_ok = cols == [f"Asset_{MANIFEST_ID}"]
    root_name = f"AssetRoot_{MANIFEST_ID}"
    root_obj = scene.objects.get(root_name)
    root_ok = (
        root_obj is not None
        and root_obj.type == "EMPTY"
        and root_obj.location.length < 1e-6
        and root_obj.rotation_euler.to_matrix().to_3x3().determinant() > 0.999
    )
    unparented = [o.name for o in scene.objects if o.name != root_name and (o.parent is None or o.parent.name != root_name)]
    cameras = [o.name for o in scene.objects if o.type == "CAMERA"]
    fonts = [o.name for o in scene.objects if o.type == "FONT"]
    curves = [o.name for o in scene.objects if o.type == "CURVE"]
    font_dbs = [f.name for f in bpy.data.fonts if f.name != "Bfont Regular"]
    ext_libs = [l.filepath for l in bpy.data.libraries]
    vis_lights = [o.name for o in light_objs if getattr(o, "visible_camera", True)]

    packed_imgs = []
    unpacked_imgs = []
    bad_img_paths = []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        pfs = [pf.filepath for pf in img.packed_files]
        entry = {"name": img.name, "size": list(img.size), "filepath": img.filepath, "packed_filepaths": pfs}
        if img.packed_file is None and len(pfs) == 0:
            unpacked_imgs.append(entry)
        else:
            packed_imgs.append(entry)
        for p in [img.filepath] + pfs:
            if not p.startswith("//") or "/Users/" in p or "\\Users\\" in p:
                bad_img_paths.append({"img": img.name, "path": p})

    # Bounds
    min_co = Vector((1e9, 1e9, 1e9))
    max_co = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_polys = 0
    for o in mesh_objs:
        total_verts += len(o.data.vertices)
        total_polys += len(o.data.polygons)
        for corner in o.bound_box:
            wc = o.matrix_world @ Vector(corner)
            min_co.x = min(min_co.x, wc.x); min_co.y = min(min_co.y, wc.y); min_co.z = min(min_co.z, wc.z)
            max_co.x = max(max_co.x, wc.x); max_co.y = max(max_co.y, wc.y); max_co.z = max(max_co.z, wc.z)

    # Materials
    flat_2node = []
    bump_count = 0
    obj_brick = []
    wave_wood = []
    img_mat_names = set()
    for mat in bpy.data.materials:
        if not mat.node_tree:
            continue
        nodes = mat.node_tree.nodes
        if len(nodes) <= 2:
            flat_2node.append(mat.name)
        if any(n.type in ("BUMP", "NORMAL_MAP") for n in nodes):
            bump_count += 1
        for n in nodes:
            if n.type == "TEX_IMAGE":
                img_mat_names.add(mat.name)
            if n.type == "TEX_BRICK":
                for inp in n.inputs:
                    if inp.name == "Vector" and inp.is_linked:
                        src = inp.links[0].from_node
                        if src.type == "TEX_COORD" and inp.links[0].from_socket.name == "Object":
                            obj_brick.append(mat.name)
                        elif src.type == "MAPPING":
                            for minp in src.inputs:
                                if minp.name == "Vector" and minp.is_linked:
                                    if minp.links[0].from_node.type == "TEX_COORD" and minp.links[0].from_socket.name == "Object":
                                        obj_brick.append(mat.name)
            if n.type == "TEX_WAVE" and any(k in mat.name.lower() for k in ("wood", "oak", "walnut", "mahogany", "plank", "cabinet")):
                wave_wood.append(mat.name)

    # Global mirrored UV check across ALL TEX_IMAGE materials
    total_img_uv_faces = 0
    mirrored_uv_faces = 0
    mirrored_uv_samples = []
    for obj in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        uv_layer = bm.loops.layers.uv.active
        mats = obj.data.materials
        if uv_layer:
            for f in bm.faces:
                mname = mats[f.material_index].name if (0 <= f.material_index < len(mats) and mats[f.material_index]) else ""
                if mname not in img_mat_names:
                    continue
                total_img_uv_faces += 1
                uvs = [l[uv_layer].uv for l in f.loops]
                signed_area = 0.0
                for k in range(len(uvs)):
                    u1, v1 = uvs[k].x, uvs[k].y
                    u2, v2 = uvs[(k + 1) % len(uvs)].x, uvs[(k + 1) % len(uvs)].y
                    signed_area += u1 * v2 - u2 * v1
                if signed_area < -1e-7:
                    mirrored_uv_faces += 1
                    if len(mirrored_uv_samples) < 10:
                        mirrored_uv_samples.append({"obj": obj.name, "mat": mname, "uv_area": round(0.5 * signed_area, 6)})
        bm.free()

    tri_count, sat_res = run_sat_audit(mesh_objs)
    islands_res = run_islands_audit(mesh_objs)
    glaze_sky_res = run_glazing_and_sky_audit(mesh_objs)

    report = {
        "building_id": BID,
        "manifest_id": MANIFEST_ID,
        "asset_path": BLEND_PATH,
        "asset_sha256": sha,
        "file_size_bytes": size_bytes,
        "blender_version": bpy.app.version_string,
        "elapsed_audit_s": round(time.time() - t0, 2),
        "contract": {
            "scene_name": scene.name,
            "sole_collection_ok": sole_col_ok,
            "collections": cols,
            "root_name": root_name,
            "root_ok": root_ok,
            "object_count": len(scene.objects),
            "mesh_count": len(mesh_objs),
            "light_count": len(light_objs),
            "total_verts": total_verts,
            "total_polys": total_polys,
            "unparented_objects": unparented,
            "camera_objects": cameras,
            "font_objects": fonts,
            "curve_objects": curves,
            "font_datablocks": font_dbs,
            "external_libraries": ext_libs,
            "visible_camera_lights": vis_lights,
            "packed_images": packed_imgs,
            "unpacked_images": unpacked_imgs,
            "bad_packed_image_paths": bad_img_paths,
        },
        "bounds_local_m": {
            "x": [round(min_co.x, 4), round(max_co.x, 4)],
            "y": [round(min_co.y, 4), round(max_co.y, 4)],
            "z": [round(min_co.z, 4), round(max_co.z, 4)],
            "min_z_ge_0": min_co.z >= -1e-6,
        },
        "materials": {
            "total_materials": len(bpy.data.materials),
            "flat_2node_count": len(flat_2node),
            "flat_2node_names": flat_2node,
            "bump_material_count": bump_count,
            "brick_tex_object_coord_materials": obj_brick,
            "wave_wood_materials": wave_wood,
        },
        "sat_coplanar_audit": {
            "triangles_evaluated": tri_count,
            "4mm": sat_res["4mm"],
            "6mm": sat_res["6mm"],
        },
        "topology_and_shells_audit": {
            "non_manifold_edges": islands_res["non_manifold_edges"],
            "smooth_gt65_edges": islands_res["smooth_gt65_edges"],
            "total_closed_shells": islands_res["total_closed_shells"],
            "inverted_count": islands_res["inverted_count"],
            "inverted_samples": islands_res["inverted_samples"],
        },
        "floating_audit": islands_res["floating"],
        "uv_mirror_audit": {
            "image_materials": sorted(img_mat_names),
            "total_image_textured_faces": total_img_uv_faces,
            "mirrored_uv_face_count": mirrored_uv_faces,
            "samples": mirrored_uv_samples,
        },
        "glazing_and_sky_audit": glaze_sky_res,
    }

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("R224 R01 INDEPENDENT AUDIT SUMMARY:", json.dumps({
        "sha256": sha[:16],
        "min_z": round(min_co.z, 4),
        "sat4": [sat_res["4mm"]["diff_mat_same_normal"], sat_res["4mm"]["cross_obj_same_mat_same_normal"], sat_res["4mm"]["same_obj_same_mat_same_normal"]],
        "sat6": [sat_res["6mm"]["diff_mat_same_normal"], sat_res["6mm"]["cross_obj_same_mat_same_normal"], sat_res["6mm"]["same_obj_same_mat_same_normal"]],
        "non_manifold": islands_res["non_manifold_edges"],
        "smooth_gt65": islands_res["smooth_gt65_edges"],
        "inverted": islands_res["inverted_count"],
        "float_18mm": islands_res["floating"]["18mm_ground_12cm"]["floating_count"],
        "float_25mm": islands_res["floating"]["25mm_ground_12cm"]["floating_count"],
        "mirrored_uvs": mirrored_uv_faces,
        "blocked_glazing": glaze_sky_res["blocked_glazing_count"],
        "sky_leaks": glaze_sky_res["sky_leaks_count"],
        "bad_img_paths": len(bad_img_paths),
    }, indent=2))

    # Render 7 independent verification probes
    gpu_ok, sky, bg = setup_render(scene)
    cam_data = bpy.data.cameras.new("_VerifierCam")
    cam_obj = bpy.data.objects.new("_VerifierCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # Exterior probes (3)
    sky.sun_rotation = math.radians(145.0)
    sky.sun_elevation = math.radians(36.0)
    bg.inputs["Strength"].default_value = 0.85
    render_probe(scene, cam_obj, "r01_probe_ext_01_se_valley_porch_sign.png",
                 (14.5, -13.5, 4.2), (4.8, -2.5, 2.2), lens=32.0, exposure=-0.1)

    sky.sun_rotation = math.radians(230.0)
    render_probe(scene, cam_obj, "r01_probe_ext_02_sw_porch_west_hvac.png",
                 (-17.5, -18.5, 5.2), (-2.0, -3.5, 2.2), lens=32.0, exposure=-0.1)

    sky.sun_rotation = math.radians(65.0)
    render_probe(scene, cam_obj, "r01_probe_ext_03_ne_monument_lindberg.png",
                 (18.0, 15.5, 4.6), (3.5, 2.5, 2.0), lens=30.0, exposure=-0.1)

    # Interior probes (4)
    sky.sun_rotation = math.radians(125.0)
    bg.inputs["Strength"].default_value = 0.55
    render_probe(scene, cam_obj, "r01_probe_int_01_reception_arch_nook.png",
                 (7.8, -3.3, 1.55), (4.0, 2.5, 1.35), lens=22.0, exposure=0.25)

    render_probe(scene, cam_obj, "r01_probe_int_02_op1_chair_window.png",
                 (-1.6, -11.5, 1.55), (-4.6, -9.2, 1.15), lens=22.0, exposure=0.25)

    render_probe(scene, cam_obj, "r01_probe_int_03_steril_cbct_corridor.png",
                 (-0.6, -2.6, 1.55), (2.4, 0.8, 1.25), lens=22.0, exposure=0.25)

    render_probe(scene, cam_obj, "r01_probe_int_04_ada_restroom_closeup.png",
                 (1.2, -4.5, 1.50), (2.6, -7.2, 1.05), lens=22.0, exposure=0.25)


if __name__ == "__main__":
    main()
