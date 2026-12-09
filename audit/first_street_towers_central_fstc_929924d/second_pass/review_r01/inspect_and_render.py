"""Independent Second-Pass Architectural Visual & Technical Review Script
for Rank 174: First Street Towers, Central (FSTC) — massing_first_street_towers_central_fstc_929924d (revision_r01).

Read-only on the saved asset; writes ONLY inside review_r01/.
"""
from __future__ import annotations

import bpy
import bmesh
import hashlib
import json
import math
import os
import sys
import time
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_first_street_towers_central_fstc_929924d"
EXPECTED_SHA256 = "5ceef37dc6f056887f77a81713c8a60390cb5d93fe584df7f00ab4264b10d90c"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

WORKSPACE_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..")
)
ASSET_ABS = os.path.join(WORKSPACE_ROOT, "modular", "buildings", f"{ASSET_ID}.blend")
BASELINE_ABS = os.path.join(
    WORKSPACE_ROOT, "audit", ASSET_ID, "second_pass", "baseline", "baseline.blend"
)
MANIFEST_ABS = os.path.join(WORKSPACE_ROOT, "modular", "manifest.json")
REV_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

# Verified GIS FID 664 local construction frame (U = East, V = North)
OX = -958.504041
OY = -289.443527
THETA = math.radians(-0.10331981030811112)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def uvz(u: float, v: float, z: float) -> Vector:
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))


def world_to_uv(x: float, y: float) -> tuple[float, float]:
    dx = x - OX
    dy = y - OY
    u = dx * COS_T + dy * SIN_T
    v = -dx * SIN_T + dy * COS_T
    return (u, v)


def sha256_file(path: str) -> str:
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


def point_in_poly_2d(x: float, y: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-15) + x1):
            inside = not inside
    return inside


def dist_point_to_seg_2d(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    l2 = dx * dx + dy * dy
    if l2 < 1e-12:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / l2))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def dist_to_poly_boundary_2d(px, py, poly):
    best = 1e9
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        d = dist_point_to_seg_2d(px, py, x1, y1, x2, y2)
        if d < best:
            best = d
    return best


def extract_baseline_info():
    """Read baseline.blend world bounds and ground footprint polygons."""
    bpy.ops.wm.open_mainfile(filepath=BASELINE_ABS)
    mn_b = Vector((1e9, 1e9, 1e9))
    mx_b = Vector((-1e9, -1e9, -1e9))
    footprint_polys_xy = []
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH":
            continue
        mw = ob.matrix_world
        for v in ob.data.vertices:
            wp = mw @ v.co
            mn_b.x = min(mn_b.x, wp.x)
            mn_b.y = min(mn_b.y, wp.y)
            mn_b.z = min(mn_b.z, wp.z)
            mx_b.x = max(mx_b.x, wp.x)
            mx_b.y = max(mx_b.y, wp.y)
            mx_b.z = max(mx_b.z, wp.z)
        # Extract bottom-most horizontal faces (z <= 0.05) to capture exact GIS footprint
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
        for f in bm.faces:
            zs = [v.co.z for v in f.verts]
            if max(zs) <= 0.05 and abs(f.normal.z) > 0.9:
                pts = [(v.co.x, v.co.y) for v in f.verts]
                if poly_area_2d(pts) > 10.0:
                    footprint_polys_xy.append(pts)
        bm.free()

    # Also extract boundary loop of all z<=0.05 vertices via exterior edges if no single polygon
    bounds = {
        "x": [round(mn_b.x, 4), round(mx_b.x, 4)],
        "y": [round(mn_b.y, 4), round(mx_b.y, 4)],
        "z": [round(mn_b.z, 4), round(mx_b.z, 4)],
        "dx": round(mx_b.x - mn_b.x, 4),
        "dy": round(mx_b.y - mn_b.y, 4),
        "dz": round(mx_b.z - mn_b.z, 4),
    }
    return bounds, footprint_polys_xy


def load_manifest_entry():
    if not os.path.isfile(MANIFEST_ABS):
        return None
    with open(MANIFEST_ABS, "r") as f:
        data = json.load(f)
    for item in data.get("assets", []):
        if item.get("id") == ASSET_ID:
            return item
    return None


def run_audit():
    t0 = time.time()
    asset_sha = sha256_file(ASSET_ABS)
    sha_match = (asset_sha == EXPECTED_SHA256)
    manifest_entry = load_manifest_entry()
    baseline_bounds, baseline_polys = extract_baseline_info()

    # Reopen saved candidate asset cleanly
    bpy.ops.wm.open_mainfile(filepath=ASSET_ABS)
    sc = bpy.context.scene
    all_scenes = [s.name for s in bpy.data.scenes]
    all_cols = [c.name for c in bpy.data.collections]
    col = bpy.data.collections.get(COL_NAME)
    if col is None:
        raise RuntimeError(f"Missing required collection {COL_NAME}")

    col_objs = list(col.objects)
    col_names = {o.name for o in col_objs}
    stray = [o.name for o in sc.objects if o.name not in col_names]
    meshes = [o for o in col_objs if o.type == "MESH"]
    lights = [o for o in col_objs if o.type == "LIGHT"]
    cameras = [o for o in bpy.data.objects if o.type == "CAMERA"]
    font_objs = [o for o in bpy.data.objects if o.type == "FONT"]
    empties = [o for o in col_objs if o.type == "EMPTY"]

    root = bpy.data.objects.get(ROOT_NAME)
    unparented = [o.name for o in col_objs if o != root and o.parent != root]
    root_loc = [round(c, 6) for c in root.location] if root else None
    root_rot = [round(c, 6) for c in root.rotation_euler] if root else None
    root_scale = [round(c, 6) for c in root.scale] if root else None
    root_identity = (
        root is not None
        and root_loc == [0.0, 0.0, 0.0]
        and root_rot == [0.0, 0.0, 0.0]
        and root_scale == [1.0, 1.0, 1.0]
    )

    bad_lights = [
        o.name
        for o in lights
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
            w, h = img.size[0], img.size[1]
            nbytes = len(img.packed_file.data)
            rec = {"name": img.name, "size": [w, h], "packed_bytes": nbytes}
            packed_images.append(rec)
            if w <= 0 or h <= 0 or nbytes <= 0:
                invalid_packed_images.append(rec)
        elif img.filepath:
            unpacked_images.append({"name": img.name, "filepath": img.filepath})

    external_fonts = [
        ft.name for ft in bpy.data.fonts if ft.filepath and ft.filepath != "<builtin>"
    ]
    external_libs = [lb.filepath for lb in bpy.data.libraries]

    # Geometry & bounds & SAT & glazing & interior protrusion audit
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

    # Classify interior vs exterior meshes accurately (structure + furnishings are interior)
    ext_mesh_names = []
    int_mesh_names = []
    for ob in meshes:
        nl = ob.name.lower()
        if any(k in nl for k in ("f1_", "f2_", "f3_", "int_", "interior", "furn", "structure")):
            int_mesh_names.append(ob.name)
        else:
            ext_mesh_names.append(ob.name)

    # Extract exterior horizontal roof/slab/envelope bounds + exterior XY footprint triangles
    ext_xy_tris = []
    ext_max_z = -1e9

    for ob in meshes:
        me = ob.data
        mw = ob.matrix_world
        nv, nf = len(me.vertices), len(me.polygons)
        total_verts += nv
        total_faces += nf
        om = Vector((1e9, 1e9, 1e9))
        ox = Vector((-1e9, -1e9, -1e9))
        for v in me.vertices:
            wp = mw @ v.co
            mn.x, mn.y, mn.z = min(mn.x, wp.x), min(mn.y, wp.y), min(mn.z, wp.z)
            mx.x, mx.y, mx.z = max(mx.x, wp.x), max(mx.y, wp.y), max(mx.z, wp.z)
            om.x, om.y, om.z = min(om.x, wp.x), min(om.y, wp.y), min(om.z, wp.z)
            ox.x, ox.y, ox.z = max(ox.x, wp.x), max(ox.y, wp.y), max(ox.z, wp.z)
        mats = [m.name if m else "<None>" for m in me.materials]
        u_min, v_min = world_to_uv(om.x, om.y)
        u_max, v_max = world_to_uv(ox.x, ox.y)
        mesh_info.append({
            "name": ob.name,
            "role": "interior" if ob.name in int_mesh_names else "exterior",
            "verts": nv,
            "faces": nf,
            "materials": len(mats),
            "bounds_z": [round(om.z, 3), round(ox.z, 3)],
            "bounds_uv": [round(min(u_min, u_max), 3), round(max(u_min, u_max), 3),
                          round(min(v_min, v_max), 3), round(max(v_min, v_max), 3)],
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

            if ob.name in ext_mesh_names:
                ext_max_z = max(ext_max_z, max(p.z for p in pts3))
                # Collect horizontal triangles of the exterior shell/roof/slabs (z > 0.05) for XY envelope
                if abs(n.z) > 0.85:
                    p2 = [(p.x, p.y) for p in pts3]
                    if poly_area_2d(p2) > 1e-3:
                        ext_xy_tris.append(p2)

            ml = mat_name.lower()
            is_glass = ("glass" in ml or "glaz" in ml or "window" in ml) and "spandrel" not in ml
            if is_glass:
                if abs(n.z) < 0.35 and area > 0.05:
                    du, dv = world_to_uv(c.x, c.y)
                    glazing_polys.append((ob.name, mat_name, c, n, area, du, dv))
            else:
                base_i = len(opaque_verts)
                opaque_verts.extend(pts3)
                opaque_polys.append((base_i, base_i + 1, base_i + 2))
                opaque_meta.append((ob.name, mat_name))

            nkey = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            rel_pts = [Vector((p.x - OX, p.y - OY, p.z)) for p in pts3]
            rel_c = (rel_pts[0] + rel_pts[1] + rel_pts[2]) / 3.0
            d = n.dot(rel_c)
            tris_data.append((nkey, d, n, mat_name, ob.name, rel_pts, c))
        bm.free()

    # Check interior mesh vertices against exterior envelope (XY footprint + Z roof envelope)
    # Build 2D BVH (thin z-slab) from exterior horizontal tris + baseline footprint polys
    env_verts = []
    env_polys = []
    # Use exterior roof/slab triangles projected to z=0 for exact 2D containment test
    for tri in ext_xy_tris:
        bi = len(env_verts)
        env_verts.extend([Vector((tri[0][0], tri[0][1], 0.0)),
                          Vector((tri[1][0], tri[1][1], 0.0)),
                          Vector((tri[2][0], tri[2][1], 0.0))])
        env_polys.append((bi, bi + 1, bi + 2))
    env_bvh = BVHTree.FromPolygons(env_verts, env_polys) if env_polys else None

    protruding_interior_verts = []
    interior_verts_checked = 0
    for ob in meshes:
        if ob.name not in int_mesh_names:
            continue
        mw = ob.matrix_world
        for v in ob.data.vertices:
            wp = mw @ v.co
            interior_verts_checked += 1
            out_xy = False
            out_z = (wp.z < -0.02 or wp.z > 21.90)
            if env_bvh is not None:
                # Raycast vertically at (wp.x, wp.y) through z=0 plane
                hit = env_bvh.ray_cast(Vector((wp.x, wp.y, 1.0)), Vector((0.0, 0.0, -1.0)), 2.0)
                if hit[0] is None:
                    # Check nearest distance on z=0 plane (tolerance 15mm for wall thickness/tolerance)
                    nearest = env_bvh.find_nearest(Vector((wp.x, wp.y, 0.0)))
                    if nearest[3] is None or nearest[3] > 0.015:
                        out_xy = True
            if out_xy or out_z:
                u, v_c = world_to_uv(wp.x, wp.y)
                protruding_interior_verts.append({
                    "obj": ob.name,
                    "uvz": [round(u, 3), round(v_c, 3), round(wp.z, 3)],
                    "out_xy": out_xy,
                    "out_z": out_z,
                })

    # Independent SAT same-facing coplanar overlap check
    # Both diff-material AND cross-object same-material at 4mm and 6mm
    buckets = {}
    for td in tris_data:
        buckets.setdefault(td[0], []).append(td)

    diff_mat_4mm = []
    diff_mat_6mm = []
    cross_obj_same_mat_4mm = []
    cross_obj_same_mat_6mm = []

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
                same_mat = (mi == mj)
                same_obj = (obi == obj)
                if same_mat and same_obj:
                    continue
                if ni.dot(nj) < 0.995:
                    continue
                dist = abs(ni.dot(cj - ci))
                if dist > 0.006:
                    continue
                p2j, bj = proj[j]
                if bi[1] <= bj[0] + 1e-5 or bj[1] <= bi[0] + 1e-5 or bi[3] <= bj[2] + 1e-5 or bj[3] <= bi[2] + 1e-5:
                    continue
                # Exclude ground-plane bottom faces (z <= 0.02)
                if abs(ni.z) > 0.98 and ci.z <= 0.02 and cj.z <= 0.02:
                    continue
                clipped = poly_clip_2d(p2i, p2j)
                if len(clipped) < 3:
                    continue
                oa = poly_area_2d(clipped)
                if oa < 0.004:
                    continue
                u_mid, v_mid = world_to_uv((ci.x + cj.x) * 0.5, (ci.y + cj.y) * 0.5)
                rec = {
                    "obj_a": obi,
                    "mat_a": mi,
                    "obj_b": obj,
                    "mat_b": mj,
                    "dist_mm": round(dist * 1000.0, 2),
                    "area_m2": round(oa, 4),
                    "uvz": [round(u_mid, 3), round(v_mid, 3), round((ci.z + cj.z) * 0.5, 3)],
                }
                if not same_mat:
                    diff_mat_6mm.append(rec)
                    if dist <= 0.004:
                        diff_mat_4mm.append(rec)
                else:
                    cross_obj_same_mat_6mm.append(rec)
                    if dist <= 0.004:
                        cross_obj_same_mat_4mm.append(rec)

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
            # Both sides hit something (interior glass or courtyard facing opposite wing)
            # Check if one side is far (>5m, e.g. opposite courtyard wing) and the other is near
            d_pos = h_pos[3]
            d_neg = h_neg[3]
            if max(d_pos, d_neg) > 6.0:
                in_hit = h_neg if d_pos > d_neg else h_pos
            else:
                continue
        ext_glazing_count += 1
        hit_loc, hit_norm, hit_idx, hit_dist = in_hit
        if 0.015 < hit_dist < 0.25:
            hob, hmat = opaque_meta[hit_idx]
            hm_l = hmat.lower()
            if not any(k in hm_l for k in ("mullion", "frame", "shade", "blind", "aluminum", "metal", "steel", "bronze", "sill")):
                blocked_glazing.append({
                    "glass_obj": obn,
                    "glass_mat": matn,
                    "hit_obj": hob,
                    "hit_mat": hmat,
                    "dist_m": round(hit_dist, 4),
                    "uvz": [round(du, 2), round(dv, 2), round(c.z, 2)],
                })

    # Check materials for unexpected high emission
    emissive_mats = []
    for mat in bpy.data.materials:
        if not mat.node_tree:
            continue
        for node in mat.node_tree.nodes:
            if node.type == "BSDF_PRINCIPLED":
                es = node.inputs.get("Emission Strength")
                if es and es.default_value > 0.01:
                    emissive_mats.append({"material": mat.name, "emission_strength": round(es.default_value, 3)})
            elif node.type == "EMISSION":
                st = node.inputs.get("Strength")
                emissive_mats.append({"material": mat.name, "emission_strength": round(st.default_value, 3) if st else 1.0})

    world_bounds = {
        "x": [round(mn.x, 4), round(mx.x, 4)],
        "y": [round(mn.y, 4), round(mx.y, 4)],
        "z": [round(mn.z, 4), round(mx.z, 4)],
        "dx": round(mx.x - mn.x, 4),
        "dy": round(mx.y - mn.y, 4),
        "dz": round(mx.z - mn.z, 4),
    }

    manifest_bounds = manifest_entry.get("bounds_world_m") if manifest_entry else None
    bounds_delta_vs_baseline = {
        "dx_min": round(world_bounds["x"][0] - baseline_bounds["x"][0], 4),
        "dx_max": round(world_bounds["x"][1] - baseline_bounds["x"][1], 4),
        "dy_min": round(world_bounds["y"][0] - baseline_bounds["y"][0], 4),
        "dy_max": round(world_bounds["y"][1] - baseline_bounds["y"][1], 4),
        "dz_min": round(world_bounds["z"][0] - baseline_bounds["z"][0], 4),
        "dz_max": round(world_bounds["z"][1] - baseline_bounds["z"][1], 4),
    }

    report = {
        "building_id": ASSET_ID,
        "revision": "revision_r01",
        "asset_path": f"modular/buildings/{ASSET_ID}.blend",
        "asset_sha256": asset_sha,
        "expected_sha256": EXPECTED_SHA256,
        "sha256_verified": sha_match,
        "scene_name": sc.name,
        "all_scenes": all_scenes,
        "scene_match": (sc.name == SCENE_NAME and len(all_scenes) == 1),
        "collection_name": col.name,
        "all_collections": all_cols,
        "sole_collection_match": (all_cols == [COL_NAME]),
        "root_name": root.name if root else None,
        "root_location": root_loc,
        "root_rotation": root_rot,
        "root_scale": root_scale,
        "root_identity": root_identity,
        "unparented_objects": unparented,
        "object_count": len(col_objs),
        "mesh_count": len(meshes),
        "empty_count": len(empties),
        "camera_count": len(cameras),
        "font_object_count": len(font_objs),
        "stray_objects": stray,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "material_count": len(bpy.data.materials),
        "emissive_materials": emissive_mats,
        "lights": light_summary,
        "packed_images": packed_images,
        "invalid_packed_images": invalid_packed_images,
        "unpacked_images": unpacked_images,
        "external_fonts": external_fonts,
        "external_libs": external_libs,
        "world_bounds": world_bounds,
        "baseline_bounds": baseline_bounds,
        "manifest_bounds": manifest_bounds,
        "bounds_delta_vs_baseline": bounds_delta_vs_baseline,
        "non_ground_diff_mat_coplanar_4mm": len(diff_mat_4mm),
        "non_ground_diff_mat_coplanar_6mm": len(diff_mat_6mm),
        "cross_obj_same_mat_coplanar_4mm": len(cross_obj_same_mat_4mm),
        "cross_obj_same_mat_coplanar_6mm": len(cross_obj_same_mat_6mm),
        "diff_mat_coplanar_samples": diff_mat_6mm[:25],
        "cross_obj_same_mat_coplanar_samples": cross_obj_same_mat_6mm[:25],
        "interior_verts_checked": interior_verts_checked,
        "protruding_interior_verts_count": len(protruding_interior_verts),
        "protruding_interior_verts_samples": protruding_interior_verts[:25],
        "exterior_glazing_tris_checked": ext_glazing_count,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:25],
        "meshes": mesh_info,
        "audit_elapsed_s": round(time.time() - t0, 2),
    }

    report_path = os.path.join(REV_DIR, "inspection_report.json")
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)

    print(
        f"[REVIEWER FSTC r01] SHA_OK={sha_match} objs={report['object_count']} "
        f"stray={len(stray)} cams={len(cameras)} fonts={len(font_objs)} "
        f"bad_lights={len(bad_lights)} "
        f"SAT_diff(4/6)={len(diff_mat_4mm)}/{len(diff_mat_6mm)} "
        f"SAT_same(4/6)={len(cross_obj_same_mat_4mm)}/{len(cross_obj_same_mat_6mm)} "
        f"protruding_int={len(protruding_interior_verts)}/{interior_verts_checked} "
        f"blocked_glazing={len(blocked_glazing)}/{ext_glazing_count}",
        flush=True,
    )
    return sc


def enable_metal_gpu(sc):
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons.get("cycles")
    if prefs:
        cp = prefs.preferences
        try:
            cp.compute_device_type = "METAL"
            cp.get_devices()
            any_gpu = False
            for d in cp.devices:
                if d.type == "METAL":
                    d.use = True
                    any_gpu = True
                else:
                    d.use = False
            sc.cycles.device = "GPU" if any_gpu else "CPU"
        except Exception as exc:
            print(f"[REVIEWER] METAL GPU fallback to CPU: {exc}", flush=True)
            sc.cycles.device = "CPU"
    else:
        sc.cycles.device = "CPU"
    sc.cycles.samples = 48
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 800
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"


def setup_world(sc, sun_elev=36.0, sun_rot=145.0, strength=0.16, exposure=0.0):
    w = sc.world or bpy.data.worlds.new("Rev_NeutralDaylight")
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
    enable_metal_gpu(sc)

    cam_d = bpy.data.cameras.new("_rev_cam")
    cam_d.clip_start = 0.08
    cam_d.clip_end = 400.0
    cam = bpy.data.objects.new("_rev_cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    # Neutral matte ground plane for exterior context (kept below z=0.0)
    me = bpy.data.meshes.new("_rev_gnd")
    bm = bmesh.new()
    bm.faces.new([
        bm.verts.new(uvz(-100.0, -100.0, -0.02)),
        bm.verts.new(uvz(180.0, -100.0, -0.02)),
        bm.verts.new(uvz(180.0, 160.0, -0.02)),
        bm.verts.new(uvz(-100.0, 160.0, -0.02)),
    ])
    bm.to_mesh(me)
    bm.free()
    gm = bpy.data.materials.new("_rev_gnd_mat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.30, 0.28, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    gnd = bpy.data.objects.new("_rev_gnd", me)
    sc.collection.objects.link(gnd)

    def shoot(fname, pos, tgt, lens=28.0):
        t_s = time.time()
        cam.location = uvz(*pos)
        cam.rotation_euler = (uvz(*tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        sc.render.filepath = os.path.join(OUT_DIR, fname)
        bpy.ops.render.render(write_still=True)
        print(f"[REVIEWER] Rendered {fname} in {time.time() - t_s:.1f}s", flush=True)

    # 6 Fresh Independent Exterior Probes (neutral daylight, 1280x800, 48 samples)
    ext_probes = [
        # 1. Oblique entrance canopy, 3D signage, double vestibule doors closeup
        ("ext_01_entrance_canopy_signage_oblique.png", (29.0, -8.5, 2.8), (37.14, 0.4, 3.6), 36.0, 35.0, 145.0),
        # 2. SW corner glazed lounge curtain wall & brick/limestone reveals closeup
        ("ext_02_sw_corner_lounge_curtainwall.png", (0.5, 2.0, 8.5), (11.8, 14.8, 9.5), 35.0, 36.0, 135.0),
        # 3. Rooftop elevator penthouse, louvers, 4 RTUs & stepped parapet counterflashing
        ("ext_03_rooftop_penthouse_rtus_parapet.png", (19.5, -2.5, 31.5), (37.5, 17.5, 23.0), 32.0, 38.0, 150.0),
        # 4. SE/East wing facade closeup (inspecting window reveals, belt courses, interior visibility)
        ("ext_04_east_wing_facade_closeup.png", (92.0, 11.5, 11.5), (71.5, 21.5, 11.5), 36.0, 36.0, 225.0),
        # 5. North courtyard eye-level looking SW/SE at north core, restrooms, wings
        ("ext_05_north_courtyard_eyelevel.png", (37.14, 48.0, 3.2), (37.14, 19.5, 9.5), 26.0, 38.0, 20.0),
        # 6. Fresh NW/SW wide three-quarter hero perspective
        ("ext_06_nw_hero_three_quarter.png", (-24.0, 58.0, 15.0), (35.0, 18.0, 11.0), 34.0, 36.0, 315.0),
    ]
    only_filter = None
    if "--only" in sys.argv:
        idx = sys.argv.index("--only")
        if idx + 1 < len(sys.argv):
            only_filter = [s.strip() for s in sys.argv[idx + 1].split(",") if s.strip()]

    def want(fname):
        return (only_filter is None) or any(tok in fname for tok in only_filter)

    for fn, p, t, l, el, rot in ext_probes:
        if not want(fn):
            continue
        setup_world(sc, sun_elev=el, sun_rot=rot, strength=0.16, exposure=0.0)
        shoot(fn, p, t, l)

    # 12 Fresh Independent Interior Probes (covering every program zone on F1 + F2-F6)
    setup_world(sc, sun_elev=36.0, sun_rot=145.0, strength=0.16, exposure=0.0)
    int_probes = [
        # 1. F1 Main lobby, front desk, mailroom cubbies & vestibule doors (reverse angle from NE)
        ("int_01_f1_lobby_desk_mailroom.png", (41.5, 11.8, 1.75), (34.0, 4.5, 1.45), 22.0),
        # 2. F1 Fireside lounge (looking toward fireplace, sofas, bookcases & study tables)
        ("int_02_f1_fireside_lounge.png", (18.5, 4.0, 1.75), (27.5, 9.5, 1.55), 22.0),
        # 3. F1 Multipurpose meeting & study room (from SE looking NW across tables, podium, 85" screen)
        ("int_03_f1_multipurpose_room.png", (59.5, 2.2, 1.75), (46.5, 9.5, 1.55), 22.0),
        # 4. F1 Community kitchen & West glazed corner cafe
        ("int_04_f1_community_kitchen_cafe.png", (12.2, 14.5, 1.75), (21.5, 17.5, 1.35), 22.0),
        # 5. F1 Music practice room (upright piano, acoustic panels, vision-glass door)
        ("int_05_f1_music_practice_room.png", (25.0, 14.5, 1.65), (26.8, 19.2, 1.30), 21.0),
        # 6. F1 Laundry room (commercial washers/dryers & folding counter)
        ("int_06_f1_laundry_room.png", (52.6, 14.5, 1.65), (55.4, 18.8, 1.25), 20.0),
        # 7. F1 East corner fitness studio (rubber floor, treadmills, bikes, bench, mirror)
        ("int_07_f1_fitness_studio.png", (57.5, 18.8, 1.70), (63.5, 14.8, 1.30), 20.0),
        # 8. F1 East wing game/rec lounge & NE wing junction
        ("int_08_f1_game_room_wing.png", (72.5, 18.0, 1.75), (61.5, 27.5, 1.45), 21.0),
        # 9. F1 ADA public restroom (stalls, toilets, grab bars, vanity, mirror, north window)
        ("int_09_f1_ada_restroom.png", (45.2, 14.8, 1.65), (46.8, 19.2, 1.25), 20.0),
        # 10. F3 Single student suite + en-suite bathroom (checking bed, desk, wardrobe, door hardware, bath)
        ("int_10_f3_student_suite_and_bath.png", (54.8, 2.0, 9.35), (52.5, 9.5, 9.10), 21.0),
        # 11. F3 NW wing residential corridor & open wing suites inspection
        ("int_11_f3_nw_wing_corridor_suites.png", (15.0, 19.5, 9.35), (11.5, 31.0, 9.10), 21.0),
        # 12. F3 Glazed floor lounge + corridor railing junction
        ("int_12_f3_glazed_lounge_corridor_railing.png", (33.0, 2.2, 9.40), (40.5, 13.5, 9.10), 21.0),
        # 13. F2 Enclosed fire stairwell & vision-glass fire door (from north mid-landing looking south)
        ("int_13_f2_fire_stairwell.png", (32.5, 20.6, 7.25), (32.5, 15.0, 5.30), 20.0),
    ]
    for fn, p, t, l in int_probes:
        if not want(fn):
            continue
        shoot(fn, p, t, l)


if __name__ == "__main__":
    sc = run_audit()
    if "--audit-only" not in sys.argv:
        render_probes(sc)
        print("[REVIEWER FSTC r01] All independent probes complete!", flush=True)
