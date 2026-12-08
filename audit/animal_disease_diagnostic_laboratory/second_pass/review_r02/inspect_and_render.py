"""Independent Second-Pass Architectural Visual & Technical Review (review_r02)
for Rank 168: Willie M. Reed Animal Disease Diagnostic Laboratory
(`animal_disease_diagnostic_laboratory`), revision_r02.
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

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
ASSET_ABS = os.path.join(ROOT_DIR, "modular", "buildings", "animal_disease_diagnostic_laboratory.blend")
BASELINE_ABS = os.path.join(
    ROOT_DIR, "audit", "animal_disease_diagnostic_laboratory", "second_pass", "baseline", "baseline.blend"
)
MANIFEST_ABS = os.path.join(ROOT_DIR, "modular", "manifest.json")
REV_DIR = os.path.join(
    ROOT_DIR, "audit", "animal_disease_diagnostic_laboratory", "second_pass", "review_r02"
)
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

EXPECTED_SHA256 = "dcfe9e2eab1a699a7d32f2edbc15f68cf3cffc43fa6adfd9d8174b981b622e19"
SCENE_NAME = "Scene"
COL_NAME = "Asset_animal_disease_diagnostic_laboratory"
ROOT_NAME = "AssetRoot_animal_disease_diagnostic_laboratory"

THETA = math.radians(-1.4589)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uv_to_local(u, v, z):
    return Vector((u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z))


def local_to_uv(x, y):
    u = x * COS_T + y * SIN_T
    v = -x * SIN_T + y * COS_T
    return u, v


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def poly_clip_2d(subject, clip_poly):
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

    out = list(subject)
    for i in range(len(clip_poly)):
        a, b = clip_poly[i], clip_poly[(i + 1) % len(clip_poly)]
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
    return out


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return abs(a) * 0.5


def point_in_poly_2d(px, py, poly):
    n = len(poly)
    inside = False
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        seg_len2 = dx * dx + dy * dy
        if seg_len2 > 1e-12:
            t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / seg_len2))
            cx, cy = x1 + t * dx, y1 + t * dy
            if (px - cx) ** 2 + (py - cy) ** 2 <= 0.05 ** 2:
                return True
        if ((y1 > py) != (y2 > py)) and (px < (x2 - x1) * (py - y1) / (y2 - y1 + 1e-30) + x1):
            inside = not inside
    return inside


def min_dist_to_poly_2d(px, py, poly):
    best = 1e9
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        seg_len2 = dx * dx + dy * dy
        if seg_len2 > 1e-12:
            t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / seg_len2))
            cx, cy = x1 + t * dx, y1 + t * dy
            d = math.hypot(px - cx, py - cy)
            if d < best:
                best = d
    return best


def extract_baseline_footprint_and_bounds():
    baseline_bounds = None
    footprint_poly = None
    if not os.path.exists(BASELINE_ABS):
        return baseline_bounds, footprint_poly

    bpy.ops.wm.open_mainfile(filepath=BASELINE_ABS)
    bcol = bpy.data.collections.get(COL_NAME)
    objs = list(bcol.objects) if bcol else list(bpy.context.scene.objects)
    mn_b = Vector((1e9, 1e9, 1e9))
    mx_b = Vector((-1e9, -1e9, -1e9))
    for ob in objs:
        if ob.type == "MESH":
            mw = ob.matrix_world
            for v in ob.data.vertices:
                wp = mw @ v.co
                mn_b.x, mn_b.y, mn_b.z = min(mn_b.x, wp.x), min(mn_b.y, wp.y), min(mn_b.z, wp.z)
                mx_b.x, mx_b.y, mx_b.z = max(mx_b.x, wp.x), max(mx_b.y, wp.y), max(mx_b.z, wp.z)
            if ob.name == "ADDL_Flat_Roof_Outline":
                adj = {}
                for e in ob.data.edges:
                    v0, v1 = e.vertices[0], e.vertices[1]
                    adj.setdefault(v0, []).append(v1)
                    adj.setdefault(v1, []).append(v0)
                if adj:
                    start = 0
                    loop_idx = [start]
                    prev = None
                    cur = start
                    for _ in range(len(ob.data.vertices) + 2):
                        nbrs = [n for n in adj.get(cur, []) if n != prev]
                        if not nbrs:
                            break
                        nxt = nbrs[0]
                        if nxt == start:
                            break
                        loop_idx.append(nxt)
                        prev, cur = cur, nxt
                    footprint_poly = [
                        (round((mw @ ob.data.vertices[i].co).x, 5), round((mw @ ob.data.vertices[i].co).y, 5))
                        for i in loop_idx
                    ]

    baseline_bounds = {
        "file": "baseline.blend",
        "x": [round(mn_b.x, 4), round(mx_b.x, 4)],
        "y": [round(mn_b.y, 4), round(mx_b.y, 4)],
        "z": [round(mn_b.z, 4), round(mx_b.z, 4)],
        "dx": round(mx_b.x - mn_b.x, 4),
        "dy": round(mx_b.y - mn_b.y, 4),
        "dz": round(mx_b.z - mn_b.z, 4),
    }
    return baseline_bounds, footprint_poly


def load_manifest_entry():
    if not os.path.exists(MANIFEST_ABS):
        return None
    with open(MANIFEST_ABS, "r", encoding="utf-8") as f:
        data = json.load(f)
    for item in data.get("assets", []):
        if item.get("id") == "animal_disease_diagnostic_laboratory":
            return {
                "id": item.get("id"),
                "kind": item.get("kind"),
                "scene": item.get("scene"),
                "collection": item.get("collection"),
                "local_coordinates": item.get("local_coordinates"),
                "placement_origin_xy_m": item.get("placement_origin_xy_m"),
                "local_bounds_m": item.get("local_bounds_m"),
            }
    return None


def run_audit():
    actual_sha = sha256_file(ASSET_ABS)
    baseline_bounds, footprint_poly = extract_baseline_footprint_and_bounds()
    manifest_entry = load_manifest_entry()

    bpy.ops.wm.open_mainfile(filepath=ASSET_ABS)
    sc = bpy.context.scene
    all_cols = [c.name for c in bpy.data.collections]
    col = bpy.data.collections.get(COL_NAME)
    if col is None:
        raise RuntimeError(f"Missing collection {COL_NAME}")

    col_objs = list(col.objects)
    col_names = {o.name for o in col_objs}
    stray = [o.name for o in sc.objects if o.name not in col_names]
    meshes = [o for o in col_objs if o.type == "MESH"]
    lights = [o for o in col_objs if o.type == "LIGHT"]
    cameras = [o for o in sc.objects if o.type == "CAMERA"]
    font_objs = [o.name for o in sc.objects if o.type == "FONT"]
    empties = [o for o in col_objs if o.type == "EMPTY"]

    root = bpy.data.objects.get(ROOT_NAME)
    root_loc = [round(c, 6) for c in root.location] if root else None
    root_rot = [round(c, 6) for c in root.rotation_euler] if root else None
    root_scale = [round(c, 6) for c in root.scale] if root else None
    unparented_non_root = [
        o.name for o in col_objs if o != root and (o.parent is None or o.parent != root)
    ]

    bad_lights = [
        o.name for o in lights
        if o.visible_camera or o.visible_glossy or o.visible_transmission
    ]
    light_summary = {
        "count": len(lights),
        "types": sorted({o.data.type for o in lights}),
        "bad_visible_lights": bad_lights,
        "min_energy": round(min((o.data.energy for o in lights), default=0.0), 2),
        "max_energy": round(max((o.data.energy for o in lights), default=0.0), 2),
    }

    packed_images = []
    invalid_packed_images = []
    unpacked_images = []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        if img.packed_file is not None:
            sz = list(img.size)
            rec = {"name": img.name, "size": sz, "bytes": len(img.packed_file.data)}
            packed_images.append(rec)
            if sz[0] <= 0 or sz[1] <= 0 or len(img.packed_file.data) == 0:
                invalid_packed_images.append(rec)
        elif img.filepath:
            unpacked_images.append({"name": img.name, "filepath": img.filepath})

    external_fonts = [ft.name for ft in bpy.data.fonts if ft.filepath and ft.filepath != "<builtin>"]
    external_libs = [lb.filepath for lb in bpy.data.libraries]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_faces = 0
    mesh_info = []

    tris_data = []
    opaque_verts = []
    opaque_polys = []
    opaque_meta = []
    glazing_polys = []

    INT_MESH_NAMES = {
        "ADDL_InteriorStructure",
        "ADDL_CeilingsLights",
        "ADDL_LabEquipment",
        "ADDL_FurnitureFixtures",
        "ADDL_MechanicalHVAC",
    }
    int_protrusions = []

    for ob in meshes:
        me = ob.data
        mw = ob.matrix_world
        nv, nf = len(me.vertices), len(me.polygons)
        total_verts += nv
        total_faces += nf
        om = Vector((1e9, 1e9, 1e9))
        ox = Vector((-1e9, -1e9, -1e9))
        is_int_mesh = ob.name.startswith("Int_") or ob.name in INT_MESH_NAMES
        for v in me.vertices:
            wp = mw @ v.co
            mn.x, mn.y, mn.z = min(mn.x, wp.x), min(mn.y, wp.y), min(mn.z, wp.z)
            mx.x, mx.y, mx.z = max(mx.x, wp.x), max(mx.y, wp.y), max(mx.z, wp.z)
            om.x, om.y, om.z = min(om.x, wp.x), min(om.y, wp.y), min(om.z, wp.z)
            ox.x, ox.y, ox.z = max(ox.x, wp.x), max(ox.y, wp.y), max(ox.z, wp.z)
            if footprint_poly and is_int_mesh:
                if not point_in_poly_2d(wp.x, wp.y, footprint_poly):
                    dist_out = min_dist_to_poly_2d(wp.x, wp.y, footprint_poly)
                    if dist_out > 0.02:
                        u, vv = local_to_uv(wp.x, wp.y)
                        int_protrusions.append({
                            "obj": ob.name,
                            "dist_out_m": round(dist_out, 4),
                            "xyz": [round(wp.x, 3), round(wp.y, 3), round(wp.z, 3)],
                            "uvz": [round(u, 3), round(vv, 3), round(wp.z, 3)],
                        })
        mats = [m.name if m else "<None>" for m in me.materials]
        mesh_info.append({
            "name": ob.name,
            "verts": nv,
            "faces": nf,
            "materials": len(mats),
            "bounds_x": [round(om.x, 3), round(ox.x, 3)],
            "bounds_y": [round(om.y, 3), round(ox.y, 3)],
            "bounds_z": [round(om.z, 3), round(ox.z, 3)],
        })

        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.faces.ensure_lookup_table()
        for f in bm.faces:
            area = f.calc_area()
            if area < 1e-4:
                continue
            mat_name = mats[f.material_index] if f.material_index < len(mats) else "<None>"
            n = f.normal
            if n.length < 1e-6:
                continue
            n = n.normalized()
            pts3 = [v.co.copy() for v in f.verts]
            c = (pts3[0] + pts3[1] + pts3[2]) / 3.0
            u, vv = local_to_uv(c.x, c.y)

            is_glass = ("glass" in mat_name.lower() or "glaz" in mat_name.lower() or "window" in mat_name.lower())
            if is_glass:
                if abs(n.z) < 0.35 and area > 0.05:
                    glazing_polys.append((ob.name, mat_name, c, n, area, u, vv))
            else:
                base_i = len(opaque_verts)
                opaque_verts.extend(pts3)
                opaque_polys.append((base_i, base_i + 1, base_i + 2))
                opaque_meta.append((ob.name, mat_name))

            nkey = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            d = n.dot(c)
            tris_data.append((nkey, d, n, mat_name, ob.name, pts3, c))
        bm.free()

    # Independent SAT same-facing coplanar overlap check:
    # BOTH diff-material AND cross-object same-material at 4mm AND 6mm!
    buckets = {}
    for td in tris_data:
        buckets.setdefault(td[0], []).append(td)

    diff_mat_4mm = []
    diff_mat_6mm = []
    same_mat_cross_4mm = []
    same_mat_cross_6mm = []

    for nkey, items in buckets.items():
        if len(items) < 2:
            continue
        items.sort(key=lambda x: x[1])
        n_ref = items[0][2]
        ref = Vector((0, 0, 1)) if abs(n_ref.z) < 0.9 else Vector((1, 0, 0))
        t1 = n_ref.cross(ref).normalized()
        t2 = n_ref.cross(t1).normalized()
        proj = []
        for it in items:
            p2 = [(p.dot(t1), p.dot(t2)) for p in it[5]]
            if (p2[1][0] - p2[0][0]) * (p2[2][1] - p2[0][1]) - (p2[1][1] - p2[0][1]) * (p2[2][0] - p2[0][0]) < 0:
                p2 = [p2[0], p2[2], p2[1]]
            xs = [q[0] for q in p2]
            ys = [q[1] for q in p2]
            proj.append((p2, (min(xs), max(xs), min(ys), max(ys))))
        m = len(items)
        for i in range(m):
            _, di, ni, mi, obi, _, ci = items[i]
            p2i, bi = proj[i]
            for j in range(i + 1, m):
                _, dj, nj, mj, obj, _, cj = items[j]
                if abs(dj - di) > 0.020:
                    break
                if mi == mj and obi == obj:
                    continue
                if ni.dot(nj) < 0.995:
                    continue
                dist = abs(ni.dot(cj - ci))
                if dist > 0.006:
                    continue
                p2j, bj = proj[j]
                if bi[1] <= bj[0] + 1e-5 or bj[1] <= bi[0] + 1e-5 or bi[3] <= bj[2] + 1e-5 or bj[3] <= bi[2] + 1e-5:
                    continue
                if abs(ni.z) > 0.98 and ci.z <= 0.02 and cj.z <= 0.02:
                    continue
                clipped = poly_clip_2d(p2i, p2j)
                if len(clipped) < 3:
                    continue
                oa = poly_area_2d(clipped)
                if oa < 0.004:
                    continue
                rec = {
                    "obj_a": obi, "mat_a": mi, "obj_b": obj, "mat_b": mj,
                    "dist_mm": round(dist * 1000.0, 2),
                    "area_m2": round(oa, 4),
                    "pos_xyz": [
                        round((ci.x + cj.x) * 0.5, 3),
                        round((ci.y + cj.y) * 0.5, 3),
                        round((ci.z + cj.z) * 0.5, 3),
                    ],
                }
                if mi == mj:
                    same_mat_cross_6mm.append(rec)
                    if dist <= 0.004:
                        same_mat_cross_4mm.append(rec)
                else:
                    diff_mat_6mm.append(rec)
                    if dist <= 0.004:
                        diff_mat_4mm.append(rec)

    # Independent blocked-exterior-glazing raycast check
    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    ext_glazing_count = 0
    blocked_glazing = []
    for obn, matn, c, n, area, du, dv in glazing_polys:
        h_pos = bvh.ray_cast(c + n * 0.02, n, 25.0)
        h_neg = bvh.ray_cast(c - n * 0.02, -n, 25.0)
        in_hit = None
        if h_pos[0] is None and h_neg[0] is not None:
            in_hit = h_neg
        elif h_neg[0] is None and h_pos[0] is not None:
            in_hit = h_pos
        elif h_pos[0] is None and h_neg[0] is None:
            ext_glazing_count += 1
            continue
        else:
            continue
        ext_glazing_count += 1
        hit_loc, hit_norm, hit_idx, hit_dist = in_hit
        if 0.015 < hit_dist < 0.25:
            hob, hmat = opaque_meta[hit_idx]
            hm_l = hmat.lower()
            if not any(k in hm_l for k in ("mullion", "frame", "shade", "blind", "aluminum", "metal", "steel", "bronze", "trim")):
                blocked_glazing.append({
                    "glass_obj": obn, "glass_mat": matn,
                    "hit_obj": hob, "hit_mat": hmat,
                    "dist_m": round(hit_dist, 4),
                    "uvz": [round(du, 2), round(dv, 2), round(c.z, 2)],
                })

    # Targeted regression verification for EVERY review_r01 finding
    roof_hatch_yellow_horiz = 0
    roof_hatch_yellow_vert = 0
    boardroom_wb_u_range = [1e9, -1e9]
    boardroom_south_wall_u_max = -1e9
    dock_north_door_u = [1e9, -1e9]
    dock_deck_u = [1e9, -1e9]
    bsl3_wood_door_v = [1e9, -1e9]
    bsl3_hood_v = [1e9, -1e9]
    nstair_south_wall_u_max = -1e9
    nstair_east_wall_u_min = 1e9
    west_pav_2f_exposed_brick_inward = 0

    for ob in meshes:
        mw = ob.matrix_world
        mats = [m.name if m else "<None>" for m in ob.data.materials]
        for p in ob.data.polygons:
            cen = mw @ p.center
            u, vv = local_to_uv(cen.x, cen.y)
            mn_p = mats[p.material_index] if p.material_index < len(mats) else ""
            vs = [mw @ ob.data.vertices[vi].co for vi in p.vertices]
            us = [local_to_uv(w.x, w.y)[0] for w in vs]
            vvs = [local_to_uv(w.x, w.y)[1] for w in vs]
            zs = [w.z for w in vs]
            # EXT-2: Roof hatch yellow rails
            if ob.name == "ADDL_RoofsPenthouse" and mn_p == "ADDL_SafetyYellow" and -6.0 < u < -3.5 and 28.5 < vv < 31.5 and cen.z > 13.0:
                if (max(zs) - min(zs)) > 0.4:
                    roof_hatch_yellow_vert += 1
                elif (max(us) - min(us)) > 0.3 or (max(vvs) - min(vvs)) > 0.3:
                    roof_hatch_yellow_horiz += 1
            # INT-1: 3F Boardroom whiteboard overhang
            if ob.name == "ADDL_FurnitureFixtures" and mn_p == "ADDL_Whiteboard" and 9.0 < cen.z < 11.5 and -9.5 < vv < -8.5:
                boardroom_wb_u_range[0] = min(boardroom_wb_u_range[0], min(us))
                boardroom_wb_u_range[1] = max(boardroom_wb_u_range[1], max(us))
            if ob.name == "ADDL_InteriorStructure" and 8.5 < cen.z < 12.1 and min(vvs) < -8.9 and max(vvs) > -9.1 and min(us) < -8.0:
                boardroom_south_wall_u_max = max(boardroom_south_wall_u_max, max(us))
            # INT-2: Receiving dock north door vs raised concrete dock deck
            if ob.name == "ADDL_DoorsFrames" and mn_p == "ADDL_GalvSteel" and 12.5 < u < 17.5 and -15.4 < vv < -14.9 and cen.z < 3.0:
                dock_north_door_u[0] = min(dock_north_door_u[0], min(us))
                dock_north_door_u[1] = max(dock_north_door_u[1], max(us))
            if ob.name == "ADDL_InteriorStructure" and mn_p == "ADDL_DockConcrete" and -17.0 < vv < -15.2 and 0.9 < max(zs) < 1.3:
                dock_deck_u[0] = min(dock_deck_u[0], min(us))
                dock_deck_u[1] = max(dock_deck_u[1], max(us))
            # INT-3: 2F BSL-3 corridor wood door vs fume hood
            if ob.name == "ADDL_DoorsFrames" and mn_p == "ADDL_OakDoor" and 0.2 < u < 0.7 and -26.0 < vv < -22.0 and 4.5 < cen.z < 7.0:
                bsl3_wood_door_v[0] = min(bsl3_wood_door_v[0], min(vvs))
                bsl3_wood_door_v[1] = max(bsl3_wood_door_v[1], max(vvs))
            if ob.name == "ADDL_LabEquipment" and mn_p == "ADDL_EquipWhite" and 0.5 < u < 1.8 and -27.0 < vv < -22.0 and 4.5 < cen.z < 7.0:
                bsl3_hood_v[0] = min(bsl3_hood_v[0], min(vvs))
                bsl3_hood_v[1] = max(bsl3_hood_v[1], max(vvs))
            # INT-4: Exposed exterior brick facing into 2F west study room
            if ob.name == "ADDL_ExteriorShell" and "Brick" in mn_p and -19.6 < u < -14.8 and -9.5 < vv < 7.5 and 4.5 < cen.z < 8.1:
                n_w = (mw.to_3x3() @ p.normal).normalized()
                nu, nv = local_to_uv(n_w.x, n_w.y)
                # Inward facing (+u toward interior, or facing into pavilion interior at v~-1.2/-8.8)
                if nu > 0.7 and u > -19.55:
                    west_pav_2f_exposed_brick_inward += 1
            # INT-5: North stairwell corner gap
            if ob.name == "ADDL_InteriorStructure" and mn_p == "ADDL_Drywall" and 36.9 < vv < 37.25 and 4.5 < cen.z < 8.1 and max(us) > 9.0:
                nstair_south_wall_u_max = max(nstair_south_wall_u_max, max(us))
            if ob.name == "ADDL_ExteriorShell" and mn_p == "ADDL_Drywall" and 37.1 < vv < 40.6 and 4.5 < cen.z < 8.1 and 10.5 < u < 11.2:
                nstair_east_wall_u_min = min(nstair_east_wall_u_min, min(us))

    # INT-2b: Raycast sky-leak check from Receiving Dock NE upper corner AND garage door panel gaps
    deps = bpy.context.evaluated_depsgraph_get()
    dock_sky_leak_rays = 0
    p_dock = uv_to_local(18.0, -15.35, 3.35)
    for az_deg in range(-15, 25, 2):
        for el_deg in range(15, 45, 2):
            az, el = math.radians(az_deg), math.radians(el_deg)
            d_vec = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
            ok, _, _, _, _, _ = sc.ray_cast(deps, p_dock, d_vec, distance=100.0)
            if not ok:
                dock_sky_leak_rays += 1

    garage_panel_gap_leaks = 0
    for z_gap in (2.218, 2.762, 3.306):
        for v_test in (-21.5, -20.5, -19.5, -27.5, -26.5):
            p_g = uv_to_local(17.8, v_test, z_gap)
            d_e = uv_to_local(1.0, 0.0, 0.0).normalized()
            ok, _, _, _, _, _ = sc.ray_cast(deps, p_g, d_e, distance=10.0)
            if not ok:
                garage_panel_gap_leaks += 1

    int_protrusions.sort(key=lambda r: -r["dist_out_m"])

    bsl3_overlap = 0.0
    if bsl3_hood_v[0] < 1e8 and bsl3_wood_door_v[0] < 1e8:
        bsl3_overlap = max(0.0, min(bsl3_hood_v[1], bsl3_wood_door_v[1]) - max(bsl3_hood_v[0], bsl3_wood_door_v[0]))

    report = {
        "building_id": "animal_disease_diagnostic_laboratory",
        "revision": "revision_r02",
        "asset_path": "modular/buildings/animal_disease_diagnostic_laboratory.blend",
        "expected_sha256": EXPECTED_SHA256,
        "asset_sha256": actual_sha,
        "sha256_verified": actual_sha == EXPECTED_SHA256,
        "scene_name": sc.name,
        "scene_match": sc.name == SCENE_NAME,
        "collections": all_cols,
        "collection_exact": all_cols == [COL_NAME],
        "root_name": root.name if root else None,
        "root_location": root_loc,
        "root_rotation": root_rot,
        "root_scale": root_scale,
        "unparented_non_root": unparented_non_root,
        "object_count": len(col_objs),
        "mesh_count": len(meshes),
        "empty_count": len(empties),
        "camera_count": len(cameras),
        "font_object_count": len(font_objs),
        "stray_objects": stray,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "material_count": len(bpy.data.materials),
        "lights": light_summary,
        "packed_images": packed_images,
        "invalid_packed_images": invalid_packed_images,
        "unpacked_images": unpacked_images,
        "external_fonts": external_fonts,
        "external_libs": external_libs,
        "local_bounds_m": {
            "x": [round(mn.x, 4), round(mx.x, 4)],
            "y": [round(mn.y, 4), round(mx.y, 4)],
            "z": [round(mn.z, 4), round(mx.z, 4)],
            "dx": round(mx.x - mn.x, 4),
            "dy": round(mx.y - mn.y, 4),
            "dz": round(mx.z - mn.z, 4),
        },
        "baseline_bounds_m": baseline_bounds,
        "manifest_entry": manifest_entry,
        "footprint_polygon_verts": len(footprint_poly) if footprint_poly else 0,
        "int_protrusion_vertex_count": len(int_protrusions),
        "int_protrusion_samples": int_protrusions[:30],
        "non_ground_diff_mat_coplanar_4mm": len(diff_mat_4mm),
        "non_ground_diff_mat_coplanar_6mm": len(diff_mat_6mm),
        "same_mat_cross_obj_coplanar_4mm": len(same_mat_cross_4mm),
        "same_mat_cross_obj_coplanar_6mm": len(same_mat_cross_6mm),
        "diff_mat_coplanar_samples": diff_mat_6mm[:25],
        "same_mat_cross_samples": same_mat_cross_6mm[:25],
        "exterior_glazing_tris_checked": ext_glazing_count,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:25],
        "regression_verification": {
            "ext1_int_protrusions": len(int_protrusions),
            "ext2_roof_hatch_yellow_vert_faces": roof_hatch_yellow_vert,
            "ext2_roof_hatch_yellow_horiz_rail_faces": roof_hatch_yellow_horiz,
            "int1_boardroom_whiteboard_u_m": [round(boardroom_wb_u_range[0], 3), round(boardroom_wb_u_range[1], 3)],
            "int1_boardroom_south_wall_u_max_m": round(boardroom_south_wall_u_max, 3),
            "int1_boardroom_whiteboard_cantilever_m": round(max(0.0, boardroom_wb_u_range[1] - boardroom_south_wall_u_max), 3),
            "int2_dock_north_door_u_m": [round(dock_north_door_u[0], 3), round(dock_north_door_u[1], 3)],
            "int2_dock_raised_deck_u_m": [round(dock_deck_u[0], 3), round(dock_deck_u[1], 3)],
            "int2_dock_door_blocked_width_m": round(max(0.0, dock_north_door_u[1] - dock_deck_u[0]), 3),
            "int2_dock_ne_corner_sky_leak_rays": dock_sky_leak_rays,
            "int2_garage_panel_gap_leaks": garage_panel_gap_leaks,
            "int3_bsl3_corridor_door_v_m": [round(bsl3_wood_door_v[0], 3), round(bsl3_wood_door_v[1], 3)],
            "int3_bsl3_fume_hood_in_door_zone": bsl3_hood_v[0] < 1e8,
            "int3_bsl3_door_overlap_v_m": round(bsl3_overlap, 3),
            "int4_west_pav_2f_inward_brick_faces": west_pav_2f_exposed_brick_inward,
            "int5_north_stairwell_south_wall_u_max_m": round(nstair_south_wall_u_max, 4),
            "int5_north_stairwell_east_wall_u_min_m": round(nstair_east_wall_u_min, 4),
            "int5_north_stairwell_corner_gap_mm": round(max(0.0, (nstair_east_wall_u_min - nstair_south_wall_u_max) * 1000.0), 2),
        },
        "meshes": mesh_info,
    }
    out_json = os.path.join(REV_DIR, "inspection_report.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(
        f"[REVIEW r02 ADDL] SHA_OK={report['sha256_verified']} objs={report['object_count']} "
        f"stray={len(stray)} cams={len(cameras)} fonts={len(font_objs)} bad_lights={len(bad_lights)} "
        f"DIFF4={len(diff_mat_4mm)} DIFF6={len(diff_mat_6mm)} "
        f"SAME4={len(same_mat_cross_4mm)} SAME6={len(same_mat_cross_6mm)} "
        f"INT_PROTRUDE={len(int_protrusions)} blocked_glazing={len(blocked_glazing)}/{ext_glazing_count} "
        f"HATCH_RAILS={roof_hatch_yellow_horiz} WB_CANT={report['regression_verification']['int1_boardroom_whiteboard_cantilever_m']} "
        f"DOCK_BLK={report['regression_verification']['int2_dock_door_blocked_width_m']} "
        f"SKY_LEAK={dock_sky_leak_rays} GARAGE_GAP={garage_panel_gap_leaks} "
        f"BSL3_OVLP={report['regression_verification']['int3_bsl3_door_overlap_v_m']} "
        f"IN_BRICK={west_pav_2f_exposed_brick_inward} STAIR_GAP={report['regression_verification']['int5_north_stairwell_corner_gap_mm']}mm",
        flush=True,
    )
    return sc, report


def setup_cycles(sc):
    sc.render.engine = "CYCLES"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        enabled_gpu = False
        for d in prefs.devices:
            if d.type == "METAL":
                d.use = True
                enabled_gpu = True
        sc.cycles.device = "GPU" if enabled_gpu else "CPU"
        print(f"  [CYCLES] device={sc.cycles.device} (METAL={enabled_gpu})", flush=True)
    except Exception as e:
        sc.cycles.device = "CPU"
        print(f"  [CYCLES] fallback CPU ({e})", flush=True)
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.samples = 48
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.045
    sc.cycles.sample_clamp_indirect = 8.0
    if hasattr(sc.cycles, "use_light_tree"):
        sc.cycles.use_light_tree = True
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 3
    sc.cycles.transparent_max_bounces = 5
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 800
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"


def setup_world(sc, sun_elev=35.0, sun_rot=145.0, strength=0.16, exposure=0.0):
    w = sc.world or bpy.data.worlds.new("Rev2_NeutralDaylight")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev)
    sky.sun_rotation = math.radians(sun_rot)
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    sc.view_settings.exposure = exposure
    sc.view_settings.gamma = 1.0


def render_probes(sc):
    setup_cycles(sc)
    cam_d = bpy.data.cameras.new("_rev2_cam")
    cam_d.clip_start = 0.08
    cam_d.clip_end = 450.0
    cam = bpy.data.objects.new("_rev2_cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    me = bpy.data.meshes.new("_rev2_gnd")
    bm = bmesh.new()
    s = 180.0
    bm.faces.new([
        bm.verts.new((-s, -s, -0.02)),
        bm.verts.new((s, -s, -0.02)),
        bm.verts.new((s, s, -0.02)),
        bm.verts.new((-s, s, -0.02)),
    ])
    bm.to_mesh(me)
    bm.free()
    gm = bpy.data.materials.new("_rev2_gnd_mat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.26, 0.27, 0.26, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    gnd = bpy.data.objects.new("_rev2_gnd", me)
    sc.collection.objects.link(gnd)

    def shoot(fname, pos, tgt, lens=28.0, elev=34.0, rot=145.0, strength=0.16, exp=0.0):
        setup_world(sc, sun_elev=elev, sun_rot=rot, strength=strength, exposure=exp)
        cam.location = Vector(pos)
        cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam_d.lens = lens
        sc.render.filepath = os.path.join(OUT_DIR, fname)
        bpy.ops.render.render(write_still=True)
        print(f"  [REV2 RENDER] {fname}", flush=True)

    only_filter = None
    for a in sys.argv:
        if a.startswith("--only="):
            only_filter = tuple(a.split("=", 1)[1].split(","))

    # 4 Fresh Independent Exterior Probes targeting EXT-1, EXT-2, EXT-3 + overall quality
    ext_probes = [
        ("ext_01_west_pavilion_facade_planter.png", uv_to_local(-31.0, -7.5, 4.2), uv_to_local(-18.5, -0.5, 4.4), 32.0, 32.0, 232.0),
        ("ext_02_rooftop_hatch_guardrails.png",     uv_to_local(-15.5, 38.0, 17.5), uv_to_local(-4.0, 29.0, 13.4), 34.0, 38.0, 295.0),
        ("ext_03_se_loading_dock_oblique.png",      uv_to_local( 32.5, -13.0, 3.8), uv_to_local( 17.5, -23.0, 2.6), 30.0, 32.0, 118.0),
        ("ext_04_nw_hero_architectural.png",        uv_to_local(-52.0,  56.0, 16.5), uv_to_local(  0.0,   4.0, 7.2), 34.0, 34.0, 308.0),
    ]
    for fn, p, t, l, el, rot in ext_probes:
        if only_filter is None or fn.startswith(only_filter):
            shoot(fn, p, t, lens=l, elev=el, rot=rot, strength=0.16, exp=0.0)

    # 10 Fresh Independent Interior Probes targeting EVERY INT-1..INT-6 fix
    int_probes = [
        ("int_01_lobby_sign_sofas_foliage.png",          uv_to_local(-13.2, -5.0,  1.85), uv_to_local( -6.0,   2.2,  1.95), 24.0, 0.25),
        ("int_02_receiving_dock_door_ne_corner.png",     uv_to_local( 12.2, -26.8,  2.05), uv_to_local( 16.5, -16.5,  1.85), 22.0, 0.25),
        ("int_03_2f_bsl3_clear_door_autoclave.png",      uv_to_local(  7.2, -29.5,  6.15), uv_to_local(  2.5, -19.0,  5.85), 22.0, 0.25),
        ("int_04_2f_west_study_drywall_corners.png",     uv_to_local(-14.2,   4.8,  6.10), uv_to_local(-18.2,  -4.5,  6.10), 22.0, 0.25),
        ("int_05_3f_boardroom_whiteboard_reverse.png",   uv_to_local( -5.2,   6.8, 10.15), uv_to_local(-12.2,  -5.5,  9.85), 24.0, 0.25),
        ("int_06_2f_faculty_office_reverse.png",         uv_to_local(-13.8, -22.2,  6.05), uv_to_local( -3.0, -21.8,  5.65), 24.0, 0.25),
        ("int_07_north_stairwell_upper_sealed.png",      uv_to_local(  3.2,  39.4,  5.95), uv_to_local(  9.5,  38.0,  6.35), 22.0, 0.30),
        ("int_08_central_stairwell_landing_fixed.png",   uv_to_local(-13.8, -14.8,  6.00), uv_to_local( -9.0, -10.2,  5.60), 22.0, 0.30),
        ("int_09_3f_digital_pathology_scanners_closeup.png", uv_to_local( 7.0,  11.5, 10.05), uv_to_local(  1.5,   3.5,  9.65), 26.0, 0.25),
        ("int_10_4f_mech_smooth_pipes_flanges.png",      uv_to_local(  1.2, -14.0, 14.35), uv_to_local( -1.5,  14.0, 14.15), 24.0, 0.35),
    ]
    for fn, p, t, l, exp in int_probes:
        if only_filter is None or fn.startswith(only_filter):
            shoot(fn, p, t, lens=l, elev=34.0, rot=135.0, strength=0.14, exp=exp)


if __name__ == "__main__":
    sc, rep = run_audit()
    if "--audit-only" not in sys.argv:
        render_probes(sc)
        print("[REVIEW r02 ADDL] All independent probes complete!", flush=True)
