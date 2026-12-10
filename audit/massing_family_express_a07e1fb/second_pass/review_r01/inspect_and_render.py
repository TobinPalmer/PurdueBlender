#!/usr/bin/env python3
"""Independent Second-Pass Forensic Audit & Verification Probes for R228 Family Express #33 (massing_family_express_a07e1fb) review_r01."""

import hashlib
import json
import math
import os
from collections import deque
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
ASSET_PATH = ROOT / "modular/buildings/massing_family_express_a07e1fb.blend"
REVIEW_DIR = ROOT / "audit/massing_family_express_a07e1fb/second_pass/review_r01"
RENDERS_DIR = REVIEW_DIR / "renders"
REPORT_PATH = REVIEW_DIR / "inspection_report.json"

RENDERS_DIR.mkdir(parents=True, exist_ok=True)

# Local orthogonal store reference frame (from OSM way/374563309)
ORIGIN_X, ORIGIN_Y = -565.8988, 1992.7016
EX_X, EX_Y = 0.860554, 0.509359
EY_X, EY_Y = -0.509359, 0.860554


def uvz_to_world(u: float, v: float, z: float) -> Vector:
    return Vector((ORIGIN_X + u * EX_X + v * EY_X, ORIGIN_Y + u * EX_Y + v * EY_Y, z))


def world_to_uvz(p: Vector) -> tuple[float, float, float]:
    dx = p.x - ORIGIN_X
    dy = p.y - ORIGIN_Y
    return (dx * EX_X + dy * EX_Y, dx * EY_X + dy * EY_Y, p.z)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clip_poly_2d(subject: list[tuple[float, float]], clipper: list[tuple[float, float]]) -> list[tuple[float, float]]:
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        x1, y1 = p1
        x2, y2 = p2
        x3, y3 = a
        x4, y4 = b
        denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(denom) < 1e-12:
            return p1
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))

    out = list(subject)
    for i in range(len(clipper)):
        if not out:
            break
        a = clipper[i]
        b = clipper[(i + 1) % len(clipper)]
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


def poly_area_2d(pts: list[tuple[float, float]]) -> float:
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return abs(a) * 0.5


def run_sat_aabb_2d(tris: list[dict], thresh_m: float, min_area_m2: float = 1e-5, dot_min: float = 0.994):
    """True X-axis sort-and-sweep AABB exact 2D-clipped SAT."""
    pad = thresh_m + 1e-4
    order = sorted(range(len(tris)), key=lambda i: tris[i]["xmin"])
    hits_diff_mesh = []
    hits_cross_mat = []
    hits_same_mat = []
    n = len(order)
    for idx_i in range(n):
        i = order[idx_i]
        ti = tris[i]
        max_x_i = ti["xmax"] + pad
        ni = ti["n"]
        pi0 = ti["v"][0]
        for idx_j in range(idx_i + 1, n):
            j = order[idx_j]
            tj = tris[j]
            if tj["xmin"] > max_x_i:
                break
            if ti["ymax"] + pad < tj["ymin"] or tj["ymax"] + pad < ti["ymin"]:
                continue
            if ti["zmax"] + pad < tj["zmin"] or tj["zmax"] + pad < ti["zmin"]:
                continue
            if ti["obj"] == tj["obj"] and ti["comp"] == tj["comp"]:
                # Check if triangles share a vertex/edge
                if ti["vids"] & tj["vids"]:
                    continue
            nj = tj["n"]
            dp = ni.dot(nj)
            if dp < dot_min:
                continue
            # Perpendicular plane distance at all 3 verts of j to plane of i
            dists = [abs((v - pi0).dot(ni)) for v in tj["v"]]
            if max(dists) > thresh_m:
                continue
            # Project onto 2D basis in plane i
            u_ax = ti["u_ax"]
            v_ax = ti["v_ax"]
            p_i = [((v - pi0).dot(u_ax), (v - pi0).dot(v_ax)) for v in ti["v"]]
            p_j = [((v - pi0).dot(u_ax), (v - pi0).dot(v_ax)) for v in tj["v"]]
            # Ensure CCW orientation for Sutherland-Hodgman clipper
            def orient_ccw(tri2d):
                area2 = (tri2d[1][0] - tri2d[0][0]) * (tri2d[2][1] - tri2d[0][1]) - (tri2d[1][1] - tri2d[0][1]) * (tri2d[2][0] - tri2d[0][0])
                return tri2d if area2 >= 0 else [tri2d[0], tri2d[2], tri2d[1]]

            clip_res = clip_poly_2d(orient_ccw(p_j), orient_ccw(p_i))
            area = poly_area_2d(clip_res)
            if area < min_area_m2:
                continue
            entry = {
                "obj_a": ti["obj"],
                "mat_a": ti["mat"],
                "obj_b": tj["obj"],
                "mat_b": tj["mat"],
                "dist_mm": round(sum(dists) / 3.0 * 1000.0, 2),
                "area_cm2": round(area * 1e4, 2),
                "pos_uvz": [round(x, 2) for x in world_to_uvz((ti["cent"] + tj["cent"]) * 0.5)],
            }
            if ti["obj"] != tj["obj"]:
                hits_diff_mesh.append(entry)
            elif ti["mat"] != tj["mat"]:
                hits_cross_mat.append(entry)
            else:
                hits_same_mat.append(entry)
    return hits_diff_mesh, hits_cross_mat, hits_same_mat


def islands_touch_exact(bvh_a: BVHTree, verts_a: list[Vector], bvh_b: BVHTree, verts_b: list[Vector], thresh_m: float) -> bool:
    for v in verts_a:
        loc, _, _, dist = bvh_b.find_nearest(v, thresh_m)
        if loc is not None and dist <= thresh_m:
            return True
    for v in verts_b:
        loc, _, _, dist = bvh_a.find_nearest(v, thresh_m)
        if loc is not None and dist <= thresh_m:
            return True
    # Also check triangle intersections
    if bvh_a.overlap(bvh_b):
        return True
    return False


def main() -> None:
    asset_sha = sha256_file(ASSET_PATH)
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))

    scene = bpy.context.scene
    colls = [c.name for c in bpy.data.collections]
    root_name = "AssetRoot_massing_family_express_a07e1fb"
    root = bpy.data.objects.get(root_name)

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    light_objs = [o for o in bpy.data.objects if o.type == "LIGHT"]
    stray_cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    stray_curves_fonts = [o.name for o in bpy.data.objects if o.type in {"CURVE", "FONT", "SURFACE", "META"}]
    unparented = [o.name for o in bpy.data.objects if o != root and o.parent != root]

    visible_area_lights = []
    for lo in light_objs:
        if lo.data.type == "AREA":
            if lo.visible_camera or lo.visible_glossy or lo.visible_transmission:
                visible_area_lights.append(lo.name)

    unpacked_images = []
    bad_image_paths = []
    for img in bpy.data.images:
        if img.name == "Render Result" or img.source == "VIEWER":
            continue
        if img.packed_file is None:
            unpacked_images.append(img.name)
        fp = img.filepath or ""
        if "/Users/" in fp or "/tmp/" in fp or (fp.startswith("/") and not fp.startswith("//")):
            bad_image_paths.append({"image": img.name, "field": "filepath", "path": fp})
        for pf in img.packed_files:
            pfp = pf.filepath or ""
            if "/Users/" in pfp or "/tmp/" in pfp or (pfp.startswith("/") and not pfp.startswith("//")):
                bad_image_paths.append({"image": img.name, "field": "packed_files", "path": pfp})

    flat_2node_mats = []
    tex_wave_wood = []
    obj_tex_brick = []
    for mat in bpy.data.materials:
        if not mat.node_tree:
            continue
        nodes = list(mat.node_tree.nodes)
        if len(nodes) <= 2:
            flat_2node_mats.append(mat.name)
        for n in nodes:
            if n.type == "TEX_WAVE" and any(k in mat.name.lower() for k in ["wood", "oak", "walnut", "ash", "timber"]):
                tex_wave_wood.append(mat.name)
            if n.type == "TEX_BRICK":
                vec_in = n.inputs.get("Vector")
                if vec_in and vec_in.is_linked:
                    src_sock = vec_in.links[0].from_socket
                    if src_sock.node.type == "TEX_COORD" and src_sock.name == "Object":
                        obj_tex_brick.append(mat.name)

    # Geometry forensic checks
    min_x = min_y = min_z = 1e9
    max_x = max_y = max_z = -1e9
    total_polys = 0
    total_tris = 0
    non_manifold_edges = 0
    smooth_gt65_edges = 0
    inverted_shells = []
    mirrored_uvs = []
    all_tris = []
    islands = []  # for exact surface-to-surface BVH BFS

    for obj in mesh_objs:
        me = obj.data
        mw = obj.matrix_world
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()

        for v in bm.verts:
            wv = mw @ v.co
            min_x = min(min_x, wv.x)
            max_x = max(max_x, wv.x)
            min_y = min(min_y, wv.y)
            max_y = max(max_y, wv.y)
            min_z = min(min_z, wv.z)
            max_z = max(max_z, wv.z)

        total_polys += len(bm.faces)
        for e in bm.edges:
            if not e.is_manifold:
                non_manifold_edges += 1
            elif len(e.link_faces) == 2 and e.link_faces[0].smooth and e.link_faces[1].smooth:
                ang = math.degrees(e.calc_face_angle(0.0))
                if ang > 65.0:
                    smooth_gt65_edges += 1

        # Mirrored image UVs
        uv_layer = bm.loops.layers.uv.active
        if uv_layer is not None:
            for f in bm.faces:
                mat = me.materials[f.material_index] if f.material_index < len(me.materials) else None
                has_img = bool(mat and mat.node_tree and any(n.type == "TEX_IMAGE" for n in mat.node_tree.nodes))
                if not has_img:
                    continue
                uvs = [loop[uv_layer].uv for loop in f.loops]
                signed_area = 0.0
                for k in range(len(uvs)):
                    u1, v1 = uvs[k]
                    u2, v2 = uvs[(k + 1) % len(uvs)]
                    signed_area += u1 * v2 - u2 * v1
                if signed_area < -1e-7:
                    mirrored_uvs.append({"obj": obj.name, "mat": mat.name if mat else None, "face": f.index})

        # Connected components (islands) via vertex/face adjacency
        visited = set()
        comp_id_of_face = {}
        comp_idx = 0
        for f in bm.faces:
            if f.index in visited:
                continue
            q = deque([f])
            visited.add(f.index)
            comp_faces = []
            comp_verts = set()
            while q:
                cf = q.popleft()
                comp_faces.append(cf)
                comp_id_of_face[cf.index] = comp_idx
                for v in cf.verts:
                    comp_verts.add(v)
                for e in cf.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            q.append(nf)

            # Check closed shell orientation (centroid-referenced signed volume)
            is_closed = all(all(e.is_manifold for e in cf.edges) for cf in comp_faces)
            w_verts_map = {v.index: (mw @ v.co) for v in comp_verts}
            w_verts_list = list(w_verts_map.values())
            centroid = sum(w_verts_list, Vector((0, 0, 0))) / max(len(w_verts_list), 1)
            comp_tris_bvh = []
            v_index_map = {}
            bvh_verts = []
            for v in comp_verts:
                v_index_map[v.index] = len(bvh_verts)
                bvh_verts.append(w_verts_map[v.index])

            signed_vol = 0.0
            for cf in comp_faces:
                vs = [v.index for v in cf.verts]
                for k in range(1, len(vs) - 1):
                    a = w_verts_map[vs[0]] - centroid
                    b = w_verts_map[vs[k]] - centroid
                    c = w_verts_map[vs[k + 1]] - centroid
                    signed_vol += a.dot(b.cross(c)) / 6.0
                    comp_tris_bvh.append((v_index_map[vs[0]], v_index_map[vs[k]], v_index_map[vs[k + 1]]))
            if is_closed and signed_vol < -1e-7:
                inverted_shells.append({
                    "obj": obj.name,
                    "comp": comp_idx,
                    "vol": round(signed_vol, 6),
                    "pos_uvz": [round(x, 2) for x in world_to_uvz(centroid)],
                })

            xs = [p.x for p in bvh_verts]
            ys = [p.y for p in bvh_verts]
            zs = [p.z for p in bvh_verts]
            islands.append({
                "obj": obj.name,
                "comp": comp_idx,
                "verts": bvh_verts,
                "bvh": BVHTree.FromPolygons(bvh_verts, comp_tris_bvh),
                "xmin": min(xs), "xmax": max(xs),
                "ymin": min(ys), "ymax": max(ys),
                "zmin": min(zs), "zmax": max(zs),
                "cent": centroid,
                "mat": me.materials[comp_faces[0].material_index].name if comp_faces[0].material_index < len(me.materials) else "NONE",
            })
            comp_idx += 1

        # Collect world triangles for SAT
        for f in bm.faces:
            mat_name = me.materials[f.material_index].name if f.material_index < len(me.materials) else "NONE"
            fverts = [(v.index, mw @ v.co) for v in f.verts]
            c_id = comp_id_of_face[f.index]
            for k in range(1, len(fverts) - 1):
                i0, v0 = fverts[0]
                i1, v1 = fverts[k]
                i2, v2 = fverts[k + 1]
                nvec = (v1 - v0).cross(v2 - v0)
                nlen = nvec.length
                if nlen < 1e-8:
                    continue
                nvec /= nlen
                u_ax = (v1 - v0)
                if u_ax.length < 1e-8:
                    continue
                u_ax.normalize()
                v_ax = nvec.cross(u_ax)
                all_tris.append({
                    "obj": obj.name,
                    "mat": mat_name,
                    "comp": c_id,
                    "vids": {i0, i1, i2},
                    "v": (v0, v1, v2),
                    "n": nvec,
                    "u_ax": u_ax,
                    "v_ax": v_ax,
                    "cent": (v0 + v1 + v2) / 3.0,
                    "xmin": min(v0.x, v1.x, v2.x), "xmax": max(v0.x, v1.x, v2.x),
                    "ymin": min(v0.y, v1.y, v2.y), "ymax": max(v0.y, v1.y, v2.y),
                    "zmin": min(v0.z, v1.z, v2.z), "zmax": max(v0.z, v1.z, v2.z),
                })
                total_tris += 1

        bm.free()

    # Exact 2D-clipped SAT at 4mm & 6mm
    sat4_diff, sat4_cross, sat4_same = run_sat_aabb_2d(all_tris, 0.004)
    sat6_diff, sat6_cross, sat6_same = run_sat_aabb_2d(all_tris, 0.006)

    # Exact surface-to-surface BVH BFS floating at 18mm & 25mm
    def run_bvh_bfs_floating(thresh_m: float):
        grounded = [isl["zmin"] <= 0.14 for isl in islands]
        q = deque([idx for idx, g in enumerate(grounded) if g])
        # Sort islands by xmin for fast AABB pruning
        order = sorted(range(len(islands)), key=lambda i: islands[i]["xmin"])
        adj_cand = [[] for _ in range(len(islands))]
        pad = thresh_m + 1e-4
        for a_idx in range(len(order)):
            i = order[a_idx]
            ii = islands[i]
            max_x = ii["xmax"] + pad
            for b_idx in range(a_idx + 1, len(order)):
                j = order[b_idx]
                jj = islands[j]
                if jj["xmin"] > max_x:
                    break
                if ii["ymax"] + pad < jj["ymin"] or jj["ymax"] + pad < ii["ymin"]:
                    continue
                if ii["zmax"] + pad < jj["zmin"] or jj["zmax"] + pad < ii["zmin"]:
                    continue
                adj_cand[i].append(j)
                adj_cand[j].append(i)
        while q:
            cur = q.popleft()
            ic = islands[cur]
            for nb in adj_cand[cur]:
                if grounded[nb]:
                    continue
                if islands_touch_exact(ic["bvh"], ic["verts"], islands[nb]["bvh"], islands[nb]["verts"], thresh_m):
                    grounded[nb] = True
                    q.append(nb)
        floating = []
        for idx, g in enumerate(grounded):
            if not g:
                isl = islands[idx]
                floating.append({
                    "obj": isl["obj"],
                    "mat": isl["mat"],
                    "zmin": round(isl["zmin"], 3),
                    "pos_uvz": [round(x, 2) for x in world_to_uvz(isl["cent"])],
                })
        return floating

    float_18 = run_bvh_bfs_floating(0.018)
    float_25 = run_bvh_bfs_floating(0.025)

    # Sky-leak audit across 10 interior zones x 121 upper-hemisphere rays
    deps = bpy.context.evaluated_depsgraph_get()
    zones = {
        "checkout": uvz_to_world(2.0, 10.5, 1.5),
        "bakery": uvz_to_world(2.5, 16.5, 1.5),
        "prep_kitchen": uvz_to_world(7.0, 19.5, 1.5),
        "java_wave": uvz_to_world(2.5, 20.0, 1.5),
        "gondolas": uvz_to_world(8.0, 10.0, 1.5),
        "cooler_vault": uvz_to_world(13.8, 10.5, 1.5),
        "cafe_sw": uvz_to_world(1.5, 3.0, 1.5),
        "restroom_w": uvz_to_world(10.0, 2.0, 1.5),
        "restroom_m": uvz_to_world(13.5, 2.0, 1.5),
        "manager_office": uvz_to_world(11.0, 19.5, 1.5),
        "dry_storage": uvz_to_world(14.0, 19.5, 1.5),
    }
    sky_leaks = {}
    for zname, orig in zones.items():
        leaks = 0
        for ai in range(11):
            el = math.radians(15.0 + ai * 7.5)
            for bi in range(11):
                az = math.radians(bi * (360.0 / 11.0))
                d = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
                hit, _, _, _, _, _ = scene.ray_cast(deps, orig, d)
                if not hit:
                    leaks += 1
        if leaks > 0:
            sky_leaks[zname] = leaks

    # Architectural diagnostics: SSE frosted restroom window vs partition wall, restroom mirror material, brick image seam
    diagnostics = {}
    frosted_uvz = []
    for obj in mesh_objs:
        me = obj.data
        mw = obj.matrix_world
        for f in me.polygons:
            mat = me.materials[f.material_index] if f.material_index < len(me.materials) else None
            if mat and "frosted" in mat.name.lower():
                for vi in f.vertices:
                    frosted_uvz.append(world_to_uvz(mw @ me.vertices[vi].co))
    if frosted_uvz:
        diagnostics["sse_frosted_window_uvz_bounds"] = {
            "u": [round(min(p[0] for p in frosted_uvz), 3), round(max(p[0] for p in frosted_uvz), 3)],
            "v": [round(min(p[1] for p in frosted_uvz), 3), round(max(p[1] for p in frosted_uvz), 3)],
            "z": [round(min(p[2] for p in frosted_uvz), 3), round(max(p[2] for p in frosted_uvz), 3)],
        }

    # Check partition walls inside restrooms (v < 4.5, u > 8.0)
    rest_part_u = []
    part_obj = bpy.data.objects.get("FEXP_Interior_SlabsCeilingsPartitions")
    if part_obj:
        mw = part_obj.matrix_world
        for f in part_obj.data.polygons:
            c = world_to_uvz(mw @ f.center)
            if 8.5 < c[0] < 15.0 and 0.2 < c[1] < 4.2 and 0.5 < c[2] < 3.0:
                n = (mw.to_3x3() @ f.normal).normalized()
                # Check if normal is along +/- u
                if abs(n.x * EX_X + n.y * EX_Y) > 0.9:
                    rest_part_u.append(round(c[0], 3))
    diagnostics["restroom_dividing_wall_u_faces"] = sorted(set(rest_part_u))

    # Check materials used on restroom vanity mirror faces
    mirror_mats = set()
    fix_obj = bpy.data.objects.get("FEXP_Interior_FoodserviceGondolasFixtures")
    if fix_obj:
        mw = fix_obj.matrix_world
        for f in fix_obj.data.polygons:
            c = world_to_uvz(mw @ f.center)
            if 8.0 < c[0] < 15.2 and 0.2 < c[1] < 4.2 and 1.3 < c[2] < 2.4:
                mat = fix_obj.data.materials[f.material_index] if f.material_index < len(fix_obj.data.materials) else None
                if mat:
                    mirror_mats.add(mat.name)
    diagnostics["restroom_upper_wall_fixture_mats"] = sorted(mirror_mats)

    # Check brick image top/bottom row brightness (seam diagnostic)
    brick_img = bpy.data.images.get("fexp_brick_russet.png")
    if brick_img and brick_img.size[0] > 0:
        w, h = brick_img.size[0], brick_img.size[1]
        px = list(brick_img.pixels)
        def row_luma(r):
            off = r * w * 4
            s = 0.0
            for x in range(w):
                s += 0.299 * px[off + 4 * x] + 0.587 * px[off + 4 * x + 1] + 0.114 * px[off + 4 * x + 2]
            return round(s / w, 4)
        diagnostics["brick_img_row_lumas"] = {
            "row_0": row_luma(0),
            "row_1": row_luma(1),
            "row_2": row_luma(2),
            "row_mid": row_luma(h // 2),
            "row_h_minus_2": row_luma(h - 2),
            "row_h_minus_1": row_luma(h - 1),
        }

    report = {
        "asset_id": "massing_family_express_a07e1fb",
        "asset_path": str(ASSET_PATH),
        "asset_sha256": asset_sha,
        "blender_version": bpy.app.version_string.split()[0],
        "scene_name": scene.name,
        "collections": colls,
        "collection_ok": colls == ["Asset_massing_family_express_a07e1fb"],
        "root_ok": root is not None and tuple(round(x, 4) for x in root.location) == (0.0, 0.0, 0.0),
        "mesh_count": len(mesh_objs),
        "light_count": len(light_objs),
        "total_polys": total_polys,
        "total_tris": total_tris,
        "material_count": len(bpy.data.materials),
        "image_count": len([i for i in bpy.data.images if i.name != "Render Result"]),
        "island_count": len(islands),
        "bounds_world": {
            "x": [round(min_x, 4), round(max_x, 4)],
            "y": [round(min_y, 4), round(max_y, 4)],
            "z": [round(min_z, 4), round(max_z, 4)],
        },
        "z_ge_0_ok": min_z >= -1e-4,
        "stray_cameras": stray_cameras,
        "stray_curves_fonts": stray_curves_fonts,
        "unparented_objects": unparented,
        "visible_area_lights": visible_area_lights,
        "unpacked_images": unpacked_images,
        "bad_image_paths": bad_image_paths,
        "flat_2node_mats": flat_2node_mats,
        "tex_wave_wood": tex_wave_wood,
        "obj_tex_brick": obj_tex_brick,
        "mirrored_img_uvs_count": len(mirrored_uvs),
        "non_manifold_edges": non_manifold_edges,
        "smooth_gt65_edges": smooth_gt65_edges,
        "inverted_shells_count": len(inverted_shells),
        "bvh_bfs_floating_18mm_count": len(float_18),
        "bvh_bfs_floating_18mm_sample": float_18[:15],
        "bvh_bfs_floating_25mm_count": len(float_25),
        "sat_aabb_2d_4mm": {
            "diff_mesh": len(sat4_diff),
            "cross_mat": len(sat4_cross),
            "same_mat": len(sat4_same),
            "sample": (sat4_diff + sat4_cross + sat4_same)[:10],
        },
        "sat_aabb_2d_6mm": {
            "diff_mesh": len(sat6_diff),
            "cross_mat": len(sat6_cross),
            "same_mat": len(sat6_same),
            "sample": (sat6_diff + sat6_cross + sat6_same)[:10],
        },
        "sky_leaks": sky_leaks,
        "diagnostics": diagnostics,
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("FORENSIC REPORT WRITTEN:", json.dumps({
        "sat4": {k: report["sat_aabb_2d_4mm"][k] for k in ("diff_mesh", "cross_mat", "same_mat")},
        "sat6": {k: report["sat_aabb_2d_6mm"][k] for k in ("diff_mesh", "cross_mat", "same_mat")},
        "float18": report["bvh_bfs_floating_18mm_count"],
        "float25": report["bvh_bfs_floating_25mm_count"],
        "non_manifold": non_manifold_edges,
        "smooth_gt65": smooth_gt65_edges,
        "inverted": len(inverted_shells),
        "sky_leaks": sky_leaks,
        "diagnostics": diagnostics,
    }, indent=2))

    # --- Render 6 Independent Cycles Verification Probes ---
    scene.render.engine = "CYCLES"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        scene.cycles.device = "GPU"
    except Exception:
        scene.cycles.device = "CPU"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.transparent_max_bounces = 16
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = -0.35

    # Ground plane & Nishita sky for exterior probes
    world = bpy.data.worlds.new("VerifierWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.65
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(215.0)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Temporary neutral concrete apron ground plane at Z=-0.005
    bpy.ops.mesh.primitive_plane_add(size=180.0, location=(ORIGIN_X - 8.0, ORIGIN_Y + 8.0, -0.005))
    gnd = bpy.context.active_object
    gmat = bpy.data.materials.new("VerifierGround")
    gmat.use_nodes = True
    gmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.48, 0.46, 0.43, 1.0)
    gmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
    gnd.data.materials.append(gmat)

    cam_data = bpy.data.cameras.new("VerifierCam")
    cam_obj = bpy.data.objects.new("VerifierCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    def render_probe(filename: str, eye_uvz: tuple, target_uvz: tuple, lens: float, exposure: float, sky_strength: float, overwrite: bool = False):
        out_path = RENDERS_DIR / filename
        if out_path.is_file() and not overwrite:
            return
        bg.inputs["Strength"].default_value = sky_strength
        scene.view_settings.exposure = exposure
        cam_data.lens = lens
        eye = uvz_to_world(*eye_uvz)
        tgt = uvz_to_world(*target_uvz)
        cam_obj.location = eye
        direction = (tgt - eye).normalized()
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(out_path)
        bpy.ops.render.render(write_still=True)

    # Probe 1: NW/SW umbrellas obstructing posters + storefront roof billboard + horizontal brick seam
    render_probe(
        "r01_probe_01_ext_nw_umbrella_poster_seam.png",
        eye_uvz=(-9.5, 25.5, 2.2),
        target_uvz=(-0.5, 17.5, 2.2),
        lens=32.0,
        exposure=-0.45,
        sky_strength=0.65,
    )
    # Probe 2: SSW canopy end-cap emblem + dispensers + SW MILK poster vs umbrella
    render_probe(
        "r01_probe_02_ext_sw_milk_poster_canopy.png",
        eye_uvz=(-15.0, -7.5, 2.0),
        target_uvz=(-1.0, 2.5, 2.0),
        lens=36.0,
        exposure=-0.45,
        sky_strength=0.65,
    )
    # Probe 3: SSE wall horizontal brick seam + frosted restroom window exterior
    render_probe(
        "r01_probe_03_ext_sse_seam_window.png",
        eye_uvz=(8.0, -11.5, 2.2),
        target_uvz=(11.2, 0.0, 2.2),
        lens=36.0,
        exposure=-0.45,
        sky_strength=0.65,
    )
    # Probe 4: Interior Women's ADA Restroom closeup (clear of doorway: vanity, mirror, misplaced side flushometer, corner seam)
    render_probe(
        "r01_probe_04_int_restroom_womens_defects.png",
        eye_uvz=(9.8, 3.2, 1.42),
        target_uvz=(11.3, 0.9, 1.18),
        lens=22.0,
        exposure=0.25,
        sky_strength=0.45,
        overwrite=True,
    )
    # Probe 5: Interior Checkout back wall + blank pastel gondolas + missing baseboards
    render_probe(
        "r01_probe_05_int_checkout_gondolas_blocks.png",
        eye_uvz=(1.0, 6.2, 1.45),
        target_uvz=(7.5, 11.2, 1.15),
        lens=26.0,
        exposure=0.25,
        sky_strength=0.45,
    )
    # Probe 6: Interior Manager's Office & Dry Storage doorway (bare walls, blank cube safe, empty stockroom)
    render_probe(
        "r01_probe_06_int_office_bare_safe.png",
        eye_uvz=(12.2, 18.2, 1.45),
        target_uvz=(10.2, 21.0, 1.15),
        lens=24.0,
        exposure=0.35,
        sky_strength=0.45,
    )
    print("ALL 6 INDEPENDENT PROBES RENDERED.")


if __name__ == "__main__":
    main()
