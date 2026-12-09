"""Independent Second-Pass Architectural Visual & Technical Reviewer audit & Cycles METAL probe
for Rank 170: Veterinary Medicine Isolation Facility (VMIF, massing_veterinary_medicine_isolation_facility_66d1305),
reviewing revision_r01.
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

ASSET_ID = "massing_veterinary_medicine_isolation_facility_66d1305"
EXPECTED_SHA256 = "e56ac6f48e21c8e50651a2567af90d8f7c7ca3561f24bb242c9817c4bdcc93e1"

WORKSPACE = os.path.abspath(".")
ASSET_ABS = os.path.join(WORKSPACE, "modular", "buildings", f"{ASSET_ID}.blend")
MANIFEST_ABS = os.path.join(WORKSPACE, "modular", "manifest.json")
GIS_ABS = os.path.join(WORKSPACE, "audit", ASSET_ID, "second_pass", "sources", "purdue_gis_vmif.json")
BASELINE_ABS = os.path.join(WORKSPACE, "audit", ASSET_ID, "second_pass", "baseline", "baseline.blend")
REV_DIR = os.path.join(WORKSPACE, "audit", ASSET_ID, "second_pass", "review_r01")
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

# Principal local frame from Purdue GIS VMIF footprint (OX, OY = West wing SW corner)
OX, OY = -138.357527, -1046.114271
THETA = math.radians(-1.1735)
UX, UY = math.cos(THETA), math.sin(THETA)
VX, VY = -UY, UX

# Exact 12-vertex cruciform footprint in local (u, v) from dossier / GIS
FOOTPRINT_UV = [
    (0.000, 0.000),
    (11.870, 0.000),
    (11.870, -7.468),
    (22.308, -7.468),
    (22.308, 0.000),
    (37.113, 0.000),
    (37.113, 10.457),
    (22.308, 10.457),
    (22.308, 12.884),
    (11.870, 12.884),
    (11.870, 10.446),
    (0.000, 10.446),
]


def uvz(u, v, z):
    return Vector((OX + u * UX + v * VX, OY + u * UY + v * VY, z))


def world_to_uv(x, y):
    dx, dy = x - OX, y - OY
    return (dx * UX + dy * UY, dx * VX + dy * VY)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def point_in_poly_2d(x, y, poly, tol=0.02):
    # First check distance to edges for tolerance
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        l2 = dx * dx + dy * dy
        if l2 > 1e-12:
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / l2))
            px, py = x1 + t * dx, y1 + t * dy
            if math.hypot(x - px, y - py) <= tol:
                return True
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-15) + xi):
            inside = not inside
        j = i
    return inside


def project_gis_ring():
    if not os.path.isfile(GIS_ABS):
        return None
    with open(GIS_ABS, "r") as f:
        data = json.load(f)
    ring = data["geometry"]["rings"][0]
    lat0, lon0 = 40.4274, -86.9137
    mxlon = 111412.84 * math.cos(math.radians(lat0))
    mlat = 111040.0
    pts = [((lon - lon0) * mxlon, (lat - lat0) * mlat) for lon, lat in ring]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    area = 0.0
    for i in range(len(pts) - 1):
        area += pts[i][0] * pts[i + 1][1] - pts[i + 1][0] * pts[i][1]
    return {
        "x": [round(min(xs), 4), round(max(xs), 4)],
        "y": [round(min(ys), 4), round(max(ys), 4)],
        "dx": round(max(xs) - min(xs), 4),
        "dy": round(max(ys) - min(ys), 4),
        "area_m2": round(abs(area) * 0.5, 3),
        "vertex_count": len(pts) - 1,
    }


def load_manifest_entry():
    if not os.path.isfile(MANIFEST_ABS):
        return None
    with open(MANIFEST_ABS, "r") as f:
        m = json.load(f)
    items = m.get("assets", m if isinstance(m, list) else [])
    for it in items:
        if it.get("id") == ASSET_ID:
            return it
    return None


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


def run_audit():
    actual_sha = sha256_file(ASSET_ABS)
    manifest_entry = load_manifest_entry()
    gis_info = project_gis_ring()

    baseline_bounds = None
    if os.path.isfile(BASELINE_ABS):
        bpy.ops.wm.open_mainfile(filepath=BASELINE_ABS)
        mn_b = Vector((1e9, 1e9, 1e9))
        mx_b = Vector((-1e9, -1e9, -1e9))
        for ob in bpy.context.scene.objects:
            if ob.type == 'MESH':
                mw = ob.matrix_world
                for v in ob.data.vertices:
                    wp = mw @ v.co
                    mn_b.x, mn_b.y, mn_b.z = min(mn_b.x, wp.x), min(mn_b.y, wp.y), min(mn_b.z, wp.z)
                    mx_b.x, mx_b.y, mx_b.z = max(mx_b.x, wp.x), max(mx_b.y, wp.y), max(mx_b.z, wp.z)
        baseline_bounds = {
            "x": [round(mn_b.x, 4), round(mx_b.x, 4)],
            "y": [round(mn_b.y, 4), round(mx_b.y, 4)],
            "z": [round(mn_b.z, 4), round(mx_b.z, 4)],
        }

    bpy.ops.wm.open_mainfile(filepath=ASSET_ABS)
    sc = bpy.context.scene
    all_scenes = [s.name for s in bpy.data.scenes]
    all_cols = [c.name for c in bpy.data.collections]
    col = bpy.data.collections.get(COL_NAME)
    if col is None:
        raise RuntimeError(f"Missing collection {COL_NAME}")

    col_objs = list(col.objects)
    col_names = {o.name for o in col_objs}
    stray = [o.name for o in sc.objects if o.name not in col_names]
    meshes = [o for o in col_objs if o.type == 'MESH']
    lights = [o for o in col_objs if o.type == 'LIGHT']
    cameras = [o for o in col_objs if o.type == 'CAMERA']
    empties = [o for o in col_objs if o.type == 'EMPTY']
    font_objs = [o.name for o in sc.objects if o.type == 'FONT']
    curve_objs = [o.name for o in sc.objects if o.type == 'CURVE']

    root = bpy.data.objects.get(ROOT_NAME)
    root_loc = [round(c, 6) for c in root.location] if root else None
    root_rot = [round(c, 6) for c in root.rotation_euler] if root else None
    root_scale = [round(c, 6) for c in root.scale] if root else None
    unparented = [o.name for o in col_objs if o != root and o.parent != root]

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
    unpacked_images = []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        if img.packed_file is not None:
            packed_images.append({"name": img.name, "size": list(img.size)})
        elif img.filepath:
            unpacked_images.append({"name": img.name, "filepath": img.filepath})

    external_fonts = [ft.name for ft in bpy.data.fonts if ft.filepath and ft.filepath != "<builtin>"]
    all_fonts = [ft.name for ft in bpy.data.fonts]
    all_curves = [cv.name for cv in bpy.data.curves]
    external_libs = [lb.filepath for lb in bpy.data.libraries]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_faces = 0
    mesh_info = []
    interior_protrusions = []

    tris_data = []
    opaque_verts = []
    opaque_polys = []
    opaque_meta = []
    glazing_polys = []

    for ob in meshes:
        me = ob.data
        mw = ob.matrix_world
        nv, nf = len(me.vertices), len(me.polygons)
        total_verts += nv
        total_faces += nf
        om = Vector((1e9, 1e9, 1e9))
        ox = Vector((-1e9, -1e9, -1e9))
        umin, umax = 1e9, -1e9
        vmin, vmax = 1e9, -1e9
        is_interior_obj = ("int" in ob.name.lower() or "furn" in ob.name.lower() or "equip" in ob.name.lower() or "mech_int" in ob.name.lower() or "ceiling" in ob.name.lower())

        for v in me.vertices:
            wp = mw @ v.co
            mn.x, mn.y, mn.z = min(mn.x, wp.x), min(mn.y, wp.y), min(mn.z, wp.z)
            mx.x, mx.y, mx.z = max(mx.x, wp.x), max(mx.y, wp.y), max(mx.z, wp.z)
            om.x, om.y, om.z = min(om.x, wp.x), min(om.y, wp.y), min(om.z, wp.z)
            ox.x, ox.y, ox.z = max(ox.x, wp.x), max(ox.y, wp.y), max(ox.z, wp.z)
            u, vv = world_to_uv(wp.x, wp.y)
            umin, umax = min(umin, u), max(umax, u)
            vmin, vmax = min(vmin, vv), max(vmax, vv)
            if is_interior_obj:
                out_xy = not point_in_poly_2d(u, vv, FOOTPRINT_UV, tol=0.025)
                out_z = (wp.z < -0.05 or wp.z > 4.28)
                if out_xy or out_z:
                    if len(interior_protrusions) < 50:
                        interior_protrusions.append({
                            "obj": ob.name,
                            "uvz": [round(u, 3), round(vv, 3), round(wp.z, 3)],
                            "out_xy": out_xy,
                            "out_z": out_z,
                        })

        mats = [m.name if m else "<None>" for m in me.materials]
        mesh_info.append({
            "name": ob.name,
            "verts": nv,
            "faces": nf,
            "materials": mats,
            "bounds_world_x": [round(om.x, 4), round(ox.x, 4)],
            "bounds_world_y": [round(om.y, 4), round(ox.y, 4)],
            "bounds_z": [round(om.z, 4), round(ox.z, 4)],
            "bounds_u": [round(umin, 3), round(umax, 3)],
            "bounds_v": [round(vmin, 3), round(vmax, 3)],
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

            is_glass = ("glass" in mat_name.lower() or "glaz" in mat_name.lower())
            if is_glass:
                if abs(n.z) < 0.35 and area > 0.02:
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

    # Independent SAT same-facing coplanar overlap check:
    # BOTH diff-material AND cross-object same-material at 4mm and 6mm
    buckets = {}
    for td in tris_data:
        buckets.setdefault(td[0], []).append(td)

    diff_4mm = []
    diff_6mm = []
    cross_same_4mm = []
    cross_same_6mm = []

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
                if same_mat and obi == obj:
                    continue
                if ni.dot(nj) < 0.995:
                    continue
                dist = abs(ni.dot(cj - ci))
                if dist > 0.006:
                    continue
                p2j, bj = proj[j]
                if bi[1] <= bj[0] + 1e-5 or bj[1] <= bi[0] + 1e-5 or bi[3] <= bj[2] + 1e-5 or bj[3] <= bi[2] + 1e-5:
                    continue
                # Skip below-grade foundation underside faces
                if abs(ni.z) > 0.98 and ci.z <= -0.20 and cj.z <= -0.20:
                    continue
                clipped = poly_clip_2d(p2i, p2j)
                if len(clipped) < 3:
                    continue
                oa = poly_area_2d(clipped)
                if oa < 0.004:
                    continue
                u_mid, v_mid = world_to_uv((ci.x + cj.x) * 0.5, (ci.y + cj.y) * 0.5)
                rec = {
                    "obj_a": obi, "mat_a": mi, "obj_b": obj, "mat_b": mj,
                    "dist_mm": round(dist * 1000.0, 2),
                    "area_m2": round(oa, 4),
                    "uvz": [round(u_mid, 3), round(v_mid, 3), round((ci.z + cj.z) * 0.5, 3)],
                }
                if same_mat:
                    cross_same_6mm.append(rec)
                    if dist <= 0.004:
                        cross_same_4mm.append(rec)
                else:
                    diff_6mm.append(rec)
                    if dist <= 0.004:
                        diff_4mm.append(rec)

    # Blocked exterior glazing raycast check
    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    ext_glazing_count = 0
    blocked_glazing = []
    for obn, matn, c, n, area, du, dv in glazing_polys:
        h_pos = bvh.ray_cast(c + n * 0.02, n, 20.0)
        h_neg = bvh.ray_cast(c - n * 0.02, -n, 20.0)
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
            if not any(k in hm_l for k in ("mullion", "frame", "shade", "blind", "aluminum", "metal", "steel")):
                blocked_glazing.append({
                    "glass_obj": obn, "glass_mat": matn,
                    "hit_obj": hob, "hit_mat": hmat,
                    "dist_m": round(hit_dist, 4),
                    "uvz": [round(du, 2), round(dv, 2), round(c.z, 2)],
                })

    # Targeted geometric diagnostic queries for visual verification
    diagnostics = {}
    # 1. Check North staff entry stoop vs door frame u-bounds
    # 2. Check West receiving bay overhead door panel Z gaps
    # 3. Check ADA restroom toilet components Z & V coordinates
    for ob in meshes:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.transform(bm, matrix=ob.matrix_world, verts=bm.verts)
        mats = [m.name if m else "<None>" for m in ob.data.materials]
        for f in bm.faces:
            c = f.calc_center_median()
            u, vv = world_to_uv(c.x, c.y)
            mname = mats[f.material_index] if f.material_index < len(mats) else "<None>"
            # North stoop around v > 12.88, u in 12..17, z < 0.3
            if vv > 12.88 and 11.5 < u < 17.5 and c.z < 0.3:
                d = diagnostics.setdefault("north_stoop_faces", {"umin": 1e9, "umax": -1e9, "vmin": 1e9, "vmax": -1e9})
                for vert in f.verts:
                    vu, vvv = world_to_uv(vert.co.x, vert.co.y)
                    d["umin"] = round(min(d["umin"], vu), 4)
                    d["umax"] = round(max(d["umax"], vu), 4)
                    d["vmin"] = round(min(d["vmin"], vvv), 4)
                    d["vmax"] = round(max(d["vmax"], vvv), 4)
            # North entry door frame around v in 12.6..13.0, u in 12.5..16.5, z in 0.2..2.5
            if 12.6 < vv < 13.05 and 12.5 < u < 16.5 and 0.2 < c.z < 2.5 and ("glass" in mname.lower() or "dark" in mname.lower() or "bronze" in mname.lower() or "frame" in mname.lower()):
                d = diagnostics.setdefault("north_door_frame_uv", {"umin": 1e9, "umax": -1e9})
                for vert in f.verts:
                    vu, _ = world_to_uv(vert.co.x, vert.co.y)
                    d["umin"] = round(min(d["umin"], vu), 4)
                    d["umax"] = round(max(d["umax"], vu), 4)
            # ADA restroom toilet around u in 17.5..19.0, v in 7.0..10.5, z in 0.15..1.1
            if 17.6 < u < 18.9 and 7.0 < vv < 10.5 and 0.15 < c.z < 1.1 and ("porcelain" in mname.lower() or "ceramic" in mname.lower() or "white" in mname.lower()):
                diagnostics.setdefault("restroom_fixture_mats", set()).add(mname)
        bm.free()
    if "restroom_fixture_mats" in diagnostics:
        diagnostics["restroom_fixture_mats"] = sorted(diagnostics["restroom_fixture_mats"])

    report = {
        "building_id": ASSET_ID,
        "revision": "revision_r01",
        "asset_path": f"modular/buildings/{ASSET_ID}.blend",
        "asset_sha256": actual_sha,
        "expected_sha256": EXPECTED_SHA256,
        "sha256_match": actual_sha == EXPECTED_SHA256,
        "scenes": all_scenes,
        "scene_name": sc.name,
        "scene_match": sc.name == SCENE_NAME and len(all_scenes) == 1,
        "collections": all_cols,
        "collection_name": col.name,
        "sole_collection": len(all_cols) == 1 and all_cols[0] == COL_NAME,
        "root_name": root.name if root else None,
        "root_location": root_loc,
        "root_rotation": root_rot,
        "root_scale": root_scale,
        "unparented_objects": unparented,
        "object_count": len(col_objs),
        "mesh_count": len(meshes),
        "empty_count": len(empties),
        "camera_count": len(cameras),
        "font_object_count": len(font_objs),
        "curve_object_count": len(curve_objs),
        "font_datablocks": all_fonts,
        "curve_datablocks": all_curves,
        "stray_objects": stray,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "material_count": len(bpy.data.materials),
        "lights": light_summary,
        "packed_images": packed_images,
        "unpacked_images": unpacked_images,
        "external_fonts": external_fonts,
        "external_libs": external_libs,
        "world_bounds": {
            "x": [round(mn.x, 4), round(mx.x, 4)],
            "y": [round(mn.y, 4), round(mx.y, 4)],
            "z": [round(mn.z, 4), round(mx.z, 4)],
            "dx": round(mx.x - mn.x, 4),
            "dy": round(mx.y - mn.y, 4),
            "dz": round(mx.z - mn.z, 4),
        },
        "manifest_bounds_world_m": manifest_entry.get("bounds_world_m") if manifest_entry else None,
        "gis_projected_footprint": gis_info,
        "baseline_bounds": baseline_bounds,
        "interior_protrusion_count": len(interior_protrusions),
        "interior_protrusion_samples": interior_protrusions[:20],
        "non_ground_diff_mat_coplanar_4mm": len(diff_4mm),
        "non_ground_diff_mat_coplanar_6mm": len(diff_6mm),
        "cross_obj_same_mat_coplanar_4mm": len(cross_same_4mm),
        "cross_obj_same_mat_coplanar_6mm": len(cross_same_6mm),
        "coplanar_diff_samples": diff_6mm[:25],
        "coplanar_cross_same_samples": cross_same_6mm[:25],
        "exterior_glazing_tris_checked": ext_glazing_count,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:25],
        "diagnostics": diagnostics,
        "meshes": mesh_info,
    }
    with open(os.path.join(REV_DIR, "inspection_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(
        f"[REVIEWER VMIF r01] SHA_OK={report['sha256_match']} objs={report['object_count']} "
        f"stray={len(stray)} cams={len(cameras)} fonts={len(font_objs)}/{len(all_fonts)} "
        f"bad_lights={len(bad_lights)}/{len(lights)} "
        f"SAT_diff4/6={len(diff_4mm)}/{len(diff_6mm)} SAT_same4/6={len(cross_same_4mm)}/{len(cross_same_6mm)} "
        f"int_protr={len(interior_protrusions)} blocked_glaz={len(blocked_glazing)}/{ext_glazing_count}",
        flush=True,
    )
    return sc


def configure_cycles_metal(sc):
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons.get("cycles")
    gpu_ok = False
    if prefs is not None:
        cprefs = prefs.preferences
        try:
            cprefs.compute_device_type = 'METAL'
            cprefs.get_devices()
            for d in cprefs.devices:
                if d.type == 'METAL':
                    d.use = True
                    gpu_ok = True
                else:
                    d.use = False
        except Exception as e:
            print(f"[REVIEWER] METAL setup fallback: {e}", flush=True)
    sc.cycles.device = 'GPU' if gpu_ok else 'CPU'
    sc.cycles.samples = 48
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.025
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 800
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    print(f"[REVIEWER] Cycles device={sc.cycles.device} (metal={gpu_ok}) 1280x800 @ 48spp OIDN", flush=True)


def setup_world(sc, sun_elev=36.0, sun_rot=145.0, strength=0.18, exposure=0.0):
    w = sc.world or bpy.data.worlds.new("_rev_sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev)
    sky.sun_rotation = math.radians(sun_rot)
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Base Contrast'
    sc.view_settings.exposure = exposure
    sc.view_settings.gamma = 1.0


def render_probes(sc):
    configure_cycles_metal(sc)

    cam_d = bpy.data.cameras.new("_rev_cam")
    cam_d.clip_start = 0.05
    cam_d.clip_end = 250.0
    cam = bpy.data.objects.new("_rev_cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    # Neutral matte campus ground plane for exterior probes
    me = bpy.data.meshes.new("_rev_gnd")
    bm = bmesh.new()
    s = 120.0
    bm.faces.new([
        bm.verts.new(uvz(-s, -s, -0.015)),
        bm.verts.new(uvz(s + 40.0, -s, -0.015)),
        bm.verts.new(uvz(s + 40.0, s, -0.015)),
        bm.verts.new(uvz(-s, s, -0.015)),
    ])
    bm.to_mesh(me)
    bm.free()
    gm = bpy.data.materials.new("_rev_gnd_mat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.30, 0.29, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    gnd = bpy.data.objects.new("_rev_gnd", me)
    sc.collection.objects.link(gnd)

    only_set = None
    if "--only" in sys.argv:
        idx = sys.argv.index("--only")
        if idx + 1 < len(sys.argv):
            only_set = set(sys.argv[idx + 1].split(","))

    def shoot(fname, pos_uvz, tgt_uvz, lens=28.0):
        if only_set is not None and fname not in only_set:
            return
        cam.location = uvz(*pos_uvz)
        cam.rotation_euler = (uvz(*tgt_uvz) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = lens
        sc.render.filepath = os.path.join(OUT_DIR, fname)
        bpy.ops.render.render(write_still=True)

    # 6 Independent Exterior Neutral-Daylight Probes
    ext_probes = [
        # (filename, pos_uvz, tgt_uvz, lens, sun_elev, sun_rot)
        ("ext_01_nw_hero_neutral.png", (-13.0, 25.0, 5.2), (16.5, 4.5, 2.3), 30.0, 35.0, 140.0),
        ("ext_02_se_hero_neutral.png", (49.0, -17.0, 5.8), (19.0, 3.5, 2.4), 30.0, 35.0, 225.0),
        ("ext_03_staff_entry_and_signage.png", (16.2, 22.8, 2.1), (16.5, 12.88, 2.15), 34.0, 38.0, 145.0),
        ("ext_04_west_receiving_bay_closeup.png", (-8.8, 6.2, 1.85), (0.0, 5.2, 1.95), 34.0, 36.0, 125.0),
        ("ext_05_roof_mansard_reentrant_and_hvac.png", (32.0, 23.0, 14.5), (17.5, 4.0, 4.5), 32.0, 42.0, 155.0),
        ("ext_06_reentrant_corner_closeup.png", (28.5, 17.5, 5.8), (22.3, 10.6, 4.2), 38.0, 40.0, 150.0),
    ]
    for fn, p, t, l, el, rot in ext_probes:
        setup_world(sc, sun_elev=el, sun_rot=rot, strength=0.18, exposure=0.0)
        shoot(fn, p, t, l)

    # 11 Independent Interior Probes (covering EVERY room + tricky spots)
    setup_world(sc, sun_elev=36.0, sun_rot=145.0, strength=0.18, exposure=0.0)
    int_probes = [
        # 1. Central corridor & stall doors/windows/protocol boards looking East
        ("int_01_corridor_east_stalls.png", (18.5, 5.22, 1.55), (34.5, 5.22, 1.45), 22.0),
        # 2. Equine stall closeup (Stall 1 NW of east wing, looking toward corridor & sliding door)
        ("int_02_equine_stall_closeup.png", (24.9, 9.1, 1.55), (22.9, 6.65, 1.35), 20.0),
        # 3. Equine stall corner fixture closeup (waterer + hay feeder + window)
        ("int_02b_equine_stall_fixtures.png", (22.9, 7.1, 1.50), (25.7, 9.8, 1.35), 22.0),
        # 4. Cattle stall (Stall 8 SE) with restraint chute
        ("int_03_cattle_stall_chute.png", (33.5, 3.4, 1.55), (36.3, 0.9, 1.25), 20.0),
        # 5. Treatment / Exam room (NW West Wing) vs archived 2005 photo
        ("int_04_treatment_exam_room.png", (1.2, 9.5, 1.55), (6.6, 7.6, 1.35), 21.0),
        # 6. Sterilization / Autoclave room (angled to show autoclave, chemical cab, sink & prep bench)
        ("int_05_sterilization_autoclave.png", (11.2, 7.1, 1.55), (8.2, 9.5, 1.30), 20.0),
        # 7. Feed, Bedding & Equipment Storage (SW West Wing - NOT rendered by builder!)
        ("int_06_feed_bedding_storage.png", (6.1, 3.4, 1.55), (1.0, 0.8, 1.25), 20.0),
        # 8. Bio-Security Laundry & Decontamination Utility (South-central West Wing - NOT rendered by builder!)
        ("int_07_laundry_decon_utility.png", (7.4, 3.4, 1.55), (11.2, 0.8, 1.25), 20.0),
        # 9. Staff Biosecurity Entrance Airlock (showing door, lockers, PPE rack, scrub sink, boot wash)
        ("int_08_staff_airlock_gowning.png", (15.7, 7.2, 1.55), (13.0, 11.8, 1.35), 20.0),
        # 10. Staff Shower & ADA Restroom closeup (checking toilet tank/bowl, vanity/sink, shower)
        ("int_09_ada_restroom_shower.png", (17.3, 7.3, 1.45), (17.9, 11.4, 1.05), 20.0),
        # 11. Clinician 24/7 CCTV Monitoring Office (wider angle)
        ("int_10_clinician_office_cctv.png", (19.5, 7.2, 1.55), (21.4, 11.2, 1.25), 19.0),
        # 12. HEPA / HVAC Mechanical Plant (angled to show boilers, piping, AHUs, BMS, floor)
        ("int_11_hepa_mechanical_plant.png", (21.2, -6.2, 1.75), (14.0, 2.5, 1.45), 19.0),
    ]
    for fn, p, t, l in int_probes:
        shoot(fn, p, t, l)

    bpy.data.objects.remove(gnd, do_unlink=True)


if __name__ == "__main__":
    sc = run_audit()
    if "--audit-only" not in sys.argv:
        render_probes(sc)
        print("[REVIEWER VMIF r01] All independent probes complete!", flush=True)
