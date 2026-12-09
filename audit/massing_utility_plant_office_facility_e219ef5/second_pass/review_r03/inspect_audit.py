import bpy
import bmesh
import math
import os
import json
import time
import hashlib
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BLEND_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_utility_plant_office_facility_e219ef5.blend"
MANIFEST_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/manifest.json"
META_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_utility_plant_office_facility_e219ef5/second_pass/revision_r03/metadata.json"
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03"
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")
os.makedirs(OUT_DIR, exist_ok=True)

ASSET_ID = "massing_utility_plant_office_facility_e219ef5"
EXPECTED_SCENE = f"Building_{ASSET_ID}"
EXPECTED_COLL = f"Asset_{ASSET_ID}"
EXPECTED_ROOT = f"AssetRoot_{ASSET_ID}"

SW_X, SW_Y = 95.6748, -1064.2407
THETA = math.radians(0.3147)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uv_to_world(u, v, z):
    x = SW_X + u * COS_T - v * SIN_T
    y = SW_Y + u * SIN_T + v * COS_T
    return Vector((x, y, z))


def world_to_uv(pt):
    dx = pt.x - SW_X
    dy = pt.y - SW_Y
    u = dx * COS_T + dy * SIN_T
    v = -dx * SIN_T + dy * COS_T
    return u, v


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def poly_area_2d(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    a = 0.0
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)


def ensure_ccw(tri):
    (x1, y1), (x2, y2), (x3, y3) = tri
    cross = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)
    if cross < 0:
        return [tri[0], tri[2], tri[1]]
    return list(tri)


def clip_poly_2d(subject, clip):
    out = list(subject)
    for i in range(len(clip)):
        if not out:
            return []
        ax, ay = clip[i]
        bx, by = clip[(i + 1) % len(clip)]
        ex, ey = bx - ax, by - ay
        inp = out
        out = []
        sx, sy = inp[-1]
        s_in = (ex * (sy - ay) - ey * (sx - ax)) >= -1e-9
        for px, py in inp:
            p_in = (ex * (py - ay) - ey * (px - ax)) >= -1e-9
            if p_in:
                if not s_in:
                    dx, dy = px - sx, py - sy
                    denom = ex * dy - ey * dx
                    if abs(denom) > 1e-12:
                        t = ((sx - ax) * dy - (sy - ay) * dx) / denom
                        out.append((ax + t * ex, ay + t * ey))
                out.append((px, py))
            elif s_in:
                dx, dy = px - sx, py - sy
                denom = ex * dy - ey * dx
                if abs(denom) > 1e-12:
                    t = ((sx - ax) * dy - (sy - ay) * dx) / denom
                    out.append((ax + t * ex, ay + t * ey))
            sx, sy, s_in = px, py, p_in
    return out


def tri_overlap_area_2d(t1, t2):
    minx1 = min(t1[0][0], t1[1][0], t1[2][0])
    maxx1 = max(t1[0][0], t1[1][0], t1[2][0])
    minx2 = min(t2[0][0], t2[1][0], t2[2][0])
    maxx2 = max(t2[0][0], t2[1][0], t2[2][0])
    if maxx1 <= minx2 + 1e-6 or maxx2 <= minx1 + 1e-6:
        return 0.0
    miny1 = min(t1[0][1], t1[1][1], t1[2][1])
    maxy1 = max(t1[0][1], t1[1][1], t1[2][1])
    miny2 = min(t2[0][1], t2[1][1], t2[2][1])
    maxy2 = max(t2[0][1], t2[1][1], t2[2][1])
    if maxy1 <= miny2 + 1e-6 or maxy2 <= miny1 + 1e-6:
        return 0.0
    clipped = clip_poly_2d(ensure_ccw(t1), ensure_ccw(t2))
    return poly_area_2d(clipped)


def tangent_basis(n):
    if abs(n.z) < 0.9:
        u = Vector((-n.y, n.x, 0.0)).normalized()
    else:
        u = Vector((1.0, 0.0, 0.0))
        u = (u - n * u.dot(n)).normalized()
    v = n.cross(u).normalized()
    return u, v


t0 = time.time()
meta = json.load(open(META_PATH))
expected_sha = meta["blend_sha256"]
actual_sha = sha256_file(BLEND_PATH)

bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
deps = bpy.context.evaluated_depsgraph_get()

manifest = json.load(open(MANIFEST_PATH))
m_entries = [
    e for e in (manifest.get("assets", manifest) if isinstance(manifest, dict) else manifest)
    if isinstance(e, dict) and e.get("id") == ASSET_ID
]
manifest_bounds = m_entries[0]["bounds_world_m"] if m_entries else [[95.5476, 116.7672], [-1064.2407, -1040.1006], [0.0, 16.0]]

scenes = [s.name for s in bpy.data.scenes]
collections = [c.name for c in bpy.data.collections]
scene = bpy.data.scenes[0]
stray_root_objs = [o.name for o in scene.collection.objects]

root_obj = bpy.data.objects.get(EXPECTED_ROOT)
root_identity_ok = False
if root_obj and root_obj.type == "EMPTY":
    loc_ok = root_obj.location.length < 1e-6
    rot_ok = Vector(root_obj.rotation_euler).length < 1e-6
    scl_ok = (Vector(root_obj.scale) - Vector((1, 1, 1))).length < 1e-6
    root_identity_ok = loc_ok and rot_ok and scl_ok

unparented = [o.name for o in bpy.data.objects if o != root_obj and o.parent != root_obj]
cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
font_objs = [o.name for o in bpy.data.objects if o.type == "FONT"]
font_dbs = [f.name for f in bpy.data.fonts]
curve_dbs = [c.name for c in bpy.data.curves]
ext_libs = [l.filepath for l in bpy.data.libraries]
unpacked_imgs = [img.name for img in bpy.data.images if img.packed_file is None and img.source == "FILE"]
packed_imgs = [{"name": img.name, "size": list(img.size)} for img in bpy.data.images if img.packed_file is not None]

# Identify all materials using TEX_IMAGE
img_mats = set()
for m in bpy.data.materials:
    if m.use_nodes and m.node_tree:
        if any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes):
            img_mats.add(m.name)

lights_info = []
bad_visible_lights = []
out_of_bounds_lights = []
for o in bpy.data.objects:
    if o.type == "LIGHT":
        vis_cam = bool(o.visible_camera)
        vis_gl = bool(o.visible_glossy)
        vis_tr = bool(o.visible_transmission)
        if vis_cam or vis_gl or vis_tr or o.data.type not in ("AREA", "POINT"):
            bad_visible_lights.append({
                "name": o.name, "type": o.data.type,
                "visible_camera": vis_cam, "visible_glossy": vis_gl, "visible_transmission": vis_tr,
            })
        pos = o.matrix_world.translation
        u, v = world_to_uv(pos)
        info = {
            "name": o.name, "type": o.data.type, "energy": round(o.data.energy, 2),
            "pos": [round(pos.x, 3), round(pos.y, 3), round(pos.z, 3)],
            "uv": [round(u, 3), round(v, 3)],
            "is_exterior": o.name.startswith("Light_Ext_"),
        }
        lights_info.append(info)
        if (
            pos.x < manifest_bounds[0][0] - 0.05 or pos.x > manifest_bounds[0][1] + 0.05
            or pos.y < manifest_bounds[1][0] - 0.05 or pos.y > manifest_bounds[1][1] + 0.05
        ):
            out_of_bounds_lights.append(info)

all_min = Vector((1e9, 1e9, 1e9))
all_max = Vector((-1e9, -1e9, -1e9))
mesh_inventory = []
tris = []
opaque_verts = []
opaque_polys = []
opaque_meta = []
glazing_faces = []
textured_panels = []

for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    eo = o.evaluated_get(deps)
    me = eo.to_mesh()
    mw = o.matrix_world
    nmat = mw.to_3x3().inverted_safe().transposed()
    mats = [m.name if m else "<None>" for m in o.data.materials]
    wverts = [mw @ v.co for v in me.vertices]
    if wverts:
        mn = Vector((min(v.x for v in wverts), min(v.y for v in wverts), min(v.z for v in wverts)))
        mx = Vector((max(v.x for v in wverts), max(v.y for v in wverts), max(v.z for v in wverts)))
        for k in range(3):
            all_min[k] = min(all_min[k], mn[k])
            all_max[k] = max(all_max[k], mx[k])
    else:
        mn = mx = Vector((0, 0, 0))

    mesh_inventory.append({
        "name": o.name,
        "verts": len(me.vertices),
        "faces": len(me.polygons),
        "bounds": [[round(mn.x, 4), round(mx.x, 4)], [round(mn.y, 4), round(mx.y, 4)], [round(mn.z, 4), round(mx.z, 4)]],
        "materials": mats,
    })

    # Collect image-textured polygons for independent mirrored-UV audit
    uvl = me.uv_layers.active
    if uvl is not None:
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else "<None>"
            if mname in img_mats and len(p.vertices) >= 3:
                loops = [me.loops[i] for i in p.loop_indices]
                P = [wverts[l.vertex_index] for l in loops]
                T = [Vector(uvl.data[i].uv) for i in p.loop_indices]
                pn = (nmat @ p.normal).normalized()
                pc = sum(P, Vector((0, 0, 0))) / len(P)
                textured_panels.append((o.name, p.index, mname, P, T, pn, pc))

    me.calc_loop_triangles()
    v_offset = len(opaque_verts)
    is_glazing_obj = ("Glazing" in o.name)
    if not is_glazing_obj:
        opaque_verts.extend(wverts)

    for lt in me.loop_triangles:
        mname = mats[lt.material_index] if lt.material_index < len(mats) else "<None>"
        v0 = wverts[lt.vertices[0]]
        v1 = wverts[lt.vertices[1]]
        v2 = wverts[lt.vertices[2]]
        e1 = v1 - v0
        e2 = v2 - v0
        cr = e1.cross(e2)
        area = 0.5 * cr.length
        if area < 1e-7:
            continue
        n = cr.normalized()
        c = (v0 + v1 + v2) / 3.0
        tris.append((o.name, mname, n, v0, v1, v2, c, area))
        if not is_glazing_obj:
            opaque_polys.append((v_offset + lt.vertices[0], v_offset + lt.vertices[1], v_offset + lt.vertices[2]))
            opaque_meta.append((o.name, mname))

    if o.name == "UPOF_Glazing":
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else "<None>"
            pverts = [wverts[idx] for idx in p.vertices]
            pn = (nmat @ p.normal).normalized()
            pc = sum(pverts, Vector((0, 0, 0))) / len(pverts)
            glazing_faces.append((o.name, mname, pverts, pn, pc, p.area))

    eo.to_mesh_clear()

bounds_world_m = [
    [round(all_min.x, 4), round(all_max.x, 4)],
    [round(all_min.y, 4), round(all_max.y, 4)],
    [round(all_min.z, 4), round(all_max.z, 4)],
]

# Exact SAT coplanar overlap check
normal_clusters = []
for idx, tr in enumerate(tris):
    n = tr[2]
    placed = False
    for cl in normal_clusters:
        if cl[0].dot(n) > 0.9995:
            cl[1].append(idx)
            placed = True
            break
    if not placed:
        normal_clusters.append([n, [idx]])

sat_counts = {
    "diff_mat_4mm": 0, "diff_mat_6mm": 0,
    "cross_obj_same_mat_4mm": 0, "cross_obj_same_mat_6mm": 0,
    "same_obj_same_mat_4mm": 0, "same_obj_same_mat_6mm": 0,
}
sat_samples = {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []}

for rep_n, idxs in normal_clusters:
    if len(idxs) < 2:
        continue
    tu, tv = tangent_basis(rep_n)
    items = []
    for idx in idxs:
        obj, mat, n, v0, v1, v2, c, area = tris[idx]
        d = rep_n.dot(c)
        p0 = (tu.dot(v0), tv.dot(v0))
        p1 = (tu.dot(v1), tv.dot(v1))
        p2 = (tu.dot(v2), tv.dot(v2))
        minu = min(p0[0], p1[0], p2[0]); maxu = max(p0[0], p1[0], p2[0])
        minv = min(p0[1], p1[1], p2[1]); maxv = max(p0[1], p1[1], p2[1])
        items.append((d, idx, obj, mat, (p0, p1, p2), minu, maxu, minv, maxv))
    items.sort(key=lambda x: x[0])

    n_items = len(items)
    for i in range(n_items):
        di, idxi, obji, mati, ti2d, minui, maxui, minvi, maxvi = items[i]
        for j in range(i + 1, n_items):
            dj, idxj, objj, matj, tj2d, minuj, maxuj, minvj, maxvj = items[j]
            sep = dj - di
            if sep > 0.006:
                break
            if maxui <= minuj + 1e-5 or maxuj <= minui + 1e-5:
                continue
            if maxvi <= minvj + 1e-5 or maxvj <= minvi + 1e-5:
                continue
            ni = tris[idxi][2]
            ci = tris[idxi][6]
            v0j, v1j, v2j = tris[idxj][3], tris[idxj][4], tris[idxj][5]
            max_vsep = max(abs(ni.dot(v0j - ci)), abs(ni.dot(v1j - ci)), abs(ni.dot(v2j - ci)))
            if max_vsep > 0.0065:
                continue
            ov_area = tri_overlap_area_2d(ti2d, tj2d)
            if ov_area > 1e-5:
                if mati != matj:
                    cat = "diff_mat"
                elif obji != objj:
                    cat = "cross_obj_same_mat"
                else:
                    cat = "same_obj_same_mat"
                sat_counts[f"{cat}_6mm"] += 1
                if sep <= 0.004 and max_vsep <= 0.0045:
                    sat_counts[f"{cat}_4mm"] += 1
                if len(sat_samples[cat]) < 15:
                    sat_samples[cat].append({
                        "obj1": obji, "mat1": mati, "obj2": objj, "mat2": matj,
                        "sep_mm": round(sep * 1000.0, 3),
                        "overlap_cm2": round(ov_area * 1e4, 2),
                        "pos": [round(ci.x, 3), round(ci.y, 3), round(ci.z, 3)],
                    })

# Interior protrusion check
ext_wall_obj = bpy.data.objects["UPOF_Exterior_Walls"]
ew_eo = ext_wall_obj.evaluated_get(deps)
ew_me = ew_eo.to_mesh()
ew_mw = ext_wall_obj.matrix_world
ew_uvz = [(*world_to_uv(ew_mw @ v.co), (ew_mw @ v.co).z) for v in ew_me.vertices]
ew_eo.to_mesh_clear()

main_u_min = min(p[0] for p in ew_uvz)
main_u_max = max(p[0] for p in ew_uvz if p[1] < 4.0)
main_v_min = min(p[1] for p in ew_uvz)
main_v_max = max(p[1] for p in ew_uvz)
pav_u_max = max(p[0] for p in ew_uvz)
pav_verts = [p for p in ew_uvz if p[0] > main_u_max + 0.2 and p[2] > 1.5]
pav_v_min = min(p[1] for p in pav_verts) if pav_verts else 6.68
pav_v_max = max(p[1] for p in pav_verts) if pav_verts else 13.34

top_west = max(p[2] for p in ew_uvz if p[0] < main_u_min + 0.5)
top_east = max(p[2] for p in ew_uvz if abs(p[0] - main_u_max) < 0.5)
pav_top = max(p[2] for p in pav_verts) if pav_verts else 3.85


def z_roof_limit(u):
    if u > main_u_max + 0.02:
        return pav_top + 0.15
    t = (u - main_u_min) / max(1e-6, (main_u_max - main_u_min))
    return top_west + t * (top_east - top_west) + 0.10


INTERIOR_OBJS = [
    "UPOF_Ceiling_F1", "UPOF_Ceiling_F2", "UPOF_Furniture_F1", "UPOF_Furniture_F2",
    "UPOF_Interior_Doors_And_Trim", "UPOF_Interior_Glazing", "UPOF_Interior_Partitions",
    "UPOF_Interior_Perimeter_Drywall", "UPOF_Interior_Window_Casings", "UPOF_Stairwell",
]
protrusions = []
below_slab = []
for oname in INTERIOR_OBJS:
    o = bpy.data.objects.get(oname)
    if not o:
        continue
    eo = o.evaluated_get(deps)
    me = eo.to_mesh()
    mw = o.matrix_world
    for v in me.vertices:
        w = mw @ v.co
        u, vv = world_to_uv(w)
        in_main = (main_u_min - 0.01 <= u <= main_u_max + 0.01) and (main_v_min - 0.01 <= vv <= main_v_max + 0.01)
        in_pav = (main_u_max - 0.05 <= u <= pav_u_max + 0.01) and (pav_v_min - 0.01 <= vv <= pav_v_max + 0.01) and (w.z <= pav_top + 0.15)
        if not (in_main or in_pav) or w.z > z_roof_limit(u):
            protrusions.append({"obj": oname, "pos": [round(w.x, 3), round(w.y, 3), round(w.z, 3)], "uv": [round(u, 3), round(vv, 3)]})
        if w.z < 0.195:
            below_slab.append({"obj": oname, "pos": [round(w.x, 3), round(w.y, 3), round(w.z, 3)], "uv": [round(u, 3), round(vv, 3)]})
    eo.to_mesh_clear()

# Exterior glazing blocked check (5x5 raycast 0.45m)
bvh_opaque = BVHTree.FromPolygons(opaque_verts, opaque_polys)
blocked_glazing = []
panes_checked = 0
for obj_name, mat_name, pverts, pn, pc, area in glazing_faces:
    if area < 0.08 or abs(pn.z) > 0.5:
        continue
    panes_checked += 1
    tu, tv = tangent_basis(pn)
    us = [tu.dot(v - pc) for v in pverts]
    vs = [tv.dot(v - pc) for v in pverts]
    umin, umax = min(us), max(us)
    vmin, vmax = min(vs), max(vs)
    pane_hits = []
    for fu in (0.15, 0.325, 0.5, 0.675, 0.85):
        for fv in (0.15, 0.325, 0.5, 0.675, 0.85):
            pt = pc + tu * (umin + fu * (umax - umin)) + tv * (vmin + fv * (vmax - vmin))
            for sign, dlabel in ((1.0, "+n"), (-1.0, "-n")):
                orig = pt + pn * (0.025 * sign)
                ray_dir = pn * sign
                loc, norm, fidx, dist = bvh_opaque.ray_cast(orig, ray_dir, 0.45)
                if loc is not None:
                    hobj, hmat = opaque_meta[fidx]
                    pane_hits.append({
                        "dir": dlabel, "dist_m": round(dist, 3),
                        "hit_obj": hobj, "hit_mat": hmat,
                        "hit_pos": [round(loc.x, 3), round(loc.y, 3), round(loc.z, 3)],
                    })
    if pane_hits:
        blocked_glazing.append({
            "pane_center": [round(pc.x, 3), round(pc.y, 3), round(pc.z, 3)],
            "pane_uv": [round(v, 3) for v in world_to_uv(pc)],
            "pane_area_m2": round(area, 3),
            "hit_count": len(pane_hits),
            "sample_hit": pane_hits[0],
        })

# Independent Mirrored-UV audit for ALL image-textured polygons
mirrored_panels = []
panels_checked = 0
for on, pi, nm, P, T, pn, c in textured_panels:
    e1, e2 = P[1] - P[0], P[2] - P[0]
    du1, du2 = T[1] - T[0], T[2] - T[0]
    det = du1.x * du2.y - du1.y * du2.x
    if abs(det) < 1e-9:
        continue
    dPdu = (e1 * du2.y - e2 * du1.y) / det
    dPdv = (e2 * du1.x - e1 * du2.x) / det
    uv_n = dPdu.cross(dPdv)
    if uv_n.length < 1e-9:
        continue
    uv_n.normalize()
    panels_checked += 1
    # Check both geometric normal alignment and room-side clearance
    # Front of image (left-to-right reading when standing at +uv_n looking at -uv_n):
    # Wait: viewer at +uv_n looking along -uv_n sees dPdu pointing RIGHT and dPdv pointing UP
    # only if right x up = +uv_n! Wait: in right-handed coords, if right = +X and up = +Z,
    # right x up = +X x +Z = -Y. Viewer looking at wall from -Y towards +Y has +X to their right and +Z up!
    # Wait: let's verify! Stand at (0, -2, 1.5) looking toward +Y (0, 0, 1.5).
    # Your RIGHT is +X! Your UP is +Z! +X cross +Z = -Y, which points TOWARD the viewer!
    # So uv_n = dPdu.cross(dPdv) points TOWARD the viewer who sees text reading left-to-right!
    hit_p = bvh_opaque.ray_cast(c + uv_n * 0.015, uv_n, 6.0)
    hit_m = bvh_opaque.ray_cast(c - uv_n * 0.015, -uv_n, 6.0)
    dp = hit_p[3] if hit_p[0] is not None else 6.0
    dm = hit_m[3] if hit_m[0] is not None else 6.0
    # Also check whether dPdv points generally UP (for vertical wall panels)
    is_vertical = abs(uv_n.z) < 0.3
    up_ok = (dPdv.z > 0.0) if is_vertical else True
    geom_dot = uv_n.dot(pn)
    if dp < dm or not up_ok:
        u, v = world_to_uv(c)
        mirrored_panels.append({
            "obj": on, "poly": pi, "mat": nm,
            "uv_pos": [round(u, 3), round(v, 3), round(c.z, 3)],
            "front_clear_m": round(dp, 3), "back_clear_m": round(dm, 3),
            "up_ok": up_ok, "geom_dot": round(geom_dot, 3),
        })

# Exposed exterior materials indoors check
all_verts_with_glass = list(opaque_verts)
all_polys_with_glass = list(opaque_polys)
all_meta_with_glass = list(opaque_meta)
for gname in ("UPOF_Glazing", "UPOF_Interior_Glazing"):
    go = bpy.data.objects.get(gname)
    if not go:
        continue
    eo = go.evaluated_get(deps)
    me = eo.to_mesh()
    mw = go.matrix_world
    mats = [m.name if m else "<None>" for m in go.data.materials]
    voff = len(all_verts_with_glass)
    all_verts_with_glass.extend([mw @ v.co for v in me.vertices])
    me.calc_loop_triangles()
    for lt in me.loop_triangles:
        mname = mats[lt.material_index] if lt.material_index < len(mats) else "<None>"
        all_polys_with_glass.append((voff + lt.vertices[0], voff + lt.vertices[1], voff + lt.vertices[2]))
        all_meta_with_glass.append((gname, mname))
    eo.to_mesh_clear()

bvh_all = BVHTree.FromPolygons(all_verts_with_glass, all_polys_with_glass)
obj_mats = defaultdict(set)
for mi in mesh_inventory:
    for mn in mi["materials"]:
        obj_mats[mn].add(mi["name"])

EXT_KEYWORDS = (
    "Brick", "ExtMetal", "Roof", "Limestone", "Plinth", "Fascia", "Gutter",
    "Asphalt", "Sidewalk", "Concrete_Ext", "Cladding", "Siding", "RTU", "HVAC_Ext",
)
EXT_SHELL_OBJS = {"UPOF_Exterior_Walls", "UPOF_Roofs_And_HVAC"}
ext_only_mats = set()
for mn, oset in obj_mats.items():
    if any(k.lower() in mn.lower() for k in EXT_KEYWORDS):
        ext_only_mats.add(mn)
    elif oset.issubset(EXT_SHELL_OBJS):
        ext_only_mats.add(mn)

fib_dirs = []
N_RAYS = 96
golden = math.pi * (3.0 - math.sqrt(5.0))
for i in range(N_RAYS):
    y = 1.0 - (i / float(N_RAYS - 1)) * 2.0
    r = math.sqrt(max(0.0, 1.0 - y * y))
    th = golden * i
    fib_dirs.append(Vector((math.cos(th) * r, math.sin(th) * r, y)).normalized())

exposed_ext_hits = []
for li in lights_info:
    if li["is_exterior"]:
        continue
    origin = Vector(li["pos"]) + Vector((0, 0, -0.05))
    for d in fib_dirs:
        loc, norm, fidx, dist = bvh_all.ray_cast(origin, d, 25.0)
        if loc is not None:
            hobj, hmat = all_meta_with_glass[fidx]
            if hmat in ext_only_mats or hobj in ("UPOF_Exterior_Walls", "UPOF_Roofs_And_HVAC"):
                exposed_ext_hits.append({
                    "light": li["name"], "hit_obj": hobj, "hit_mat": hmat,
                    "dist_m": round(dist, 3),
                    "hit_pos": [round(loc.x, 3), round(loc.y, 3), round(loc.z, 3)],
                })
                break

# PBR material coverage audit
pbr_report = []
pbr_summary = {"total": 0, "full_pbr_bump_rough": 0, "partial_pbr": 0, "emissive_or_glass_or_image": 0, "flat_untextured": 0}
for m in bpy.data.materials:
    pbr_summary["total"] += 1
    info = {"name": m.name, "used_by": sorted(list(obj_mats.get(m.name, set())))}
    if not m.use_nodes or not m.node_tree:
        info["class"] = "flat_untextured"
        pbr_summary["flat_untextured"] += 1
        pbr_report.append(info)
        continue
    nodes = m.node_tree.nodes
    bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
    em_nodes = [n for n in nodes if n.type == "EMISSION"]
    tex_types = sorted(list({n.type for n in nodes if "TEX_" in n.type}))
    color_linked = bool(bsdf and bsdf.inputs["Base Color"].is_linked)
    rough_linked = bool(bsdf and bsdf.inputs["Roughness"].is_linked)
    norm_linked = bool(bsdf and bsdf.inputs["Normal"].is_linked)
    em_linked = bool(bsdf and "Emission Color" in bsdf.inputs and bsdf.inputs["Emission Color"].is_linked)
    em_strength = (bsdf.inputs["Emission Strength"].default_value if bsdf and "Emission Strength" in bsdf.inputs else 0.0)
    trans_val = (bsdf.inputs["Transmission Weight"].default_value if bsdf and "Transmission Weight" in bsdf.inputs else 0.0)
    alpha_val = (bsdf.inputs["Alpha"].default_value if bsdf and "Alpha" in bsdf.inputs else 1.0)
    has_img = "TEX_IMAGE" in tex_types

    if has_img or em_strength > 0.1 or em_linked or em_nodes or trans_val > 0.3 or alpha_val < 0.8:
        cls = "emissive_or_glass_or_image"
        pbr_summary["emissive_or_glass_or_image"] += 1
    elif norm_linked and (rough_linked or color_linked):
        cls = "full_pbr_bump_rough"
        pbr_summary["full_pbr_bump_rough"] += 1
    elif color_linked or rough_linked or norm_linked or tex_types:
        cls = "partial_pbr"
        pbr_summary["partial_pbr"] += 1
    else:
        cls = "flat_untextured"
        pbr_summary["flat_untextured"] += 1

    info.update({
        "class": cls, "tex_types": tex_types,
        "color_linked": color_linked, "rough_linked": rough_linked, "norm_linked": norm_linked,
    })
    pbr_report.append(info)

report = {
    "asset_id": ASSET_ID,
    "revision": "revision_r03",
    "blend_sha256": actual_sha,
    "expected_sha256": expected_sha,
    "sha256_match": actual_sha == expected_sha,
    "blender_version": bpy.app.version_string,
    "scene_ok": scenes == [EXPECTED_SCENE],
    "scenes": scenes,
    "collection_ok": collections == [EXPECTED_COLL],
    "collections": collections,
    "stray_root_objects": stray_root_objs,
    "root_empty_ok": root_identity_ok,
    "unparented_objects": unparented,
    "cameras": cameras,
    "font_objects": font_objs,
    "font_datablocks": font_dbs,
    "curve_datablocks": curve_dbs,
    "external_libraries": ext_libs,
    "unpacked_images": unpacked_imgs,
    "packed_images_count": len(packed_imgs),
    "packed_images": packed_imgs,
    "light_count": len(lights_info),
    "bad_visible_lights": bad_visible_lights,
    "out_of_bounds_lights": out_of_bounds_lights,
    "bounds_world_m": bounds_world_m,
    "manifest_bounds_world_m": manifest_bounds,
    "bounds_delta_m": {
        "x_min_diff": round(bounds_world_m[0][0] - manifest_bounds[0][0], 4),
        "x_max_diff": round(bounds_world_m[0][1] - manifest_bounds[0][1], 4),
        "y_min_diff": round(bounds_world_m[1][0] - manifest_bounds[1][0], 4),
        "y_max_diff": round(bounds_world_m[1][1] - manifest_bounds[1][1], 4),
        "z_min": bounds_world_m[2][0],
        "z_max": bounds_world_m[2][1],
    },
    "footprint_uv_verified": {
        "main_u": [round(main_u_min, 3), round(main_u_max, 3)],
        "main_v": [round(main_v_min, 3), round(main_v_max, 3)],
        "pav_u_max": round(pav_u_max, 3),
        "pav_v": [round(pav_v_min, 3), round(pav_v_max, 3)],
        "roof_top_west_z": round(top_west, 3),
        "roof_top_east_z": round(top_east, 3),
        "pav_top_z": round(pav_top, 3),
    },
    "sat_overlaps": sat_counts,
    "sat_samples": sat_samples,
    "interior_protrusions_count": len(protrusions),
    "interior_protrusions_samples": protrusions[:15],
    "interior_below_f1_slab_count": len(below_slab),
    "interior_below_f1_slab_samples": below_slab[:15],
    "ext_glazing_panes_checked": panes_checked,
    "blocked_exterior_glazing_count": len(blocked_glazing),
    "blocked_exterior_glazing_samples": blocked_glazing[:20],
    "mirrored_panels_checked": panels_checked,
    "mirrored_panels_suspects_count": len(mirrored_panels),
    "mirrored_panels_suspects": mirrored_panels[:20],
    "exposed_exterior_materials_indoors_count": len(exposed_ext_hits),
    "exposed_exterior_materials_indoors_samples": exposed_ext_hits[:15],
    "pbr_summary": pbr_summary,
    "pbr_materials": pbr_report,
    "mesh_inventory": mesh_inventory,
    "audit_seconds": round(time.time() - t0, 2),
}

with open(REPORT_PATH, "w") as f:
    json.dump(report, f, indent=2)
print(f"[DONE] Independent audit saved to {REPORT_PATH} in {report['audit_seconds']}s")
print("SUMMARY:", json.dumps({
    "sha256_match": report["sha256_match"],
    "scene_ok": report["scene_ok"],
    "collection_ok": report["collection_ok"],
    "root_empty_ok": report["root_empty_ok"],
    "unpacked_images": len(unpacked_imgs),
    "packed_images": len(packed_imgs),
    "sat_overlaps": sat_counts,
    "interior_protrusions": len(protrusions),
    "below_slab": len(below_slab),
    "blocked_glazing": len(blocked_glazing),
    "mirrored_panels": len(mirrored_panels),
    "exposed_ext_indoors": len(exposed_ext_hits),
    "pbr_summary": pbr_summary,
}, indent=2))
