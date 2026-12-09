"""
Revision r03 Fresh-Reopen Technical Audit & Cycles METAL GPU Verification Suite
for Rank 176: Sigma Chi Fraternity (massing_sigma_chi_fid828)

Verifies ALL 7 review_r02 fixes (R2-E01, R2-I01..R2-I06) with:
  - Exact triangulated SAT coplanar overlap audit (ALL 3 categories at 4mm & 6mm)
  - Exact 62-direction interior raycast from EVERY light checking for exposed SC_Brick / SC_SlateRoof / SC_Stucco
  - Exact 3x3 blocked exterior glazing check & interior protrusion / Floor 1 slab check (< 0.556m)
  - Neutral-daylight Cycles METAL GPU renders (1280x800, 48 spp, OIDN) into revision_r03/
"""
import bpy
import bmesh
import os
import sys
import json
import math
import hashlib
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_sigma_chi_fid828.blend"
OUT_DIR    = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_sigma_chi_fid828/second_pass/revision_r03"
EXT_DIR    = os.path.join(OUT_DIR, "renders_exterior")
INT_DIR    = os.path.join(OUT_DIR, "renders_interior")
AUDIT_JSON = os.path.join(OUT_DIR, "audit_report.json")
for d in (EXT_DIR, INT_DIR):
    os.makedirs(d, exist_ok=True)

FOOTPRINT_CCW = [
    (874.5032, -251.4737),
    (861.3872, -278.1862),
    (874.4370, -283.9963),
    (883.9357, -264.1866),
    (896.2358, -269.4694),
    (899.8546, -261.8155),
]
ORIGIN = Vector((FOOTPRINT_CCW[1][0], FOOTPRINT_CCW[1][1], 0.0))
V_DIR  = (Vector((FOOTPRINT_CCW[0][0], FOOTPRINT_CCW[0][1], 0.0)) - ORIGIN).normalized()
U_DIR  = Vector((V_DIR.y, -V_DIR.x, 0.0)).normalized()

def uvz_to_world(u, v, z):
    return ORIGIN + U_DIR * u + V_DIR * v + Vector((0.0, 0.0, z))

def world_to_uvz(p):
    d = p - ORIGIN
    return (d.dot(U_DIR), d.dot(V_DIR), p.z)

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def point_in_poly_2d(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]; xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-18) + xi):
            inside = not inside
        j = i
    return inside

def dist_to_segment_2d(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    c1 = vx * wx + vy * wy
    if c1 <= 0.0: return math.hypot(px - ax, py - ay)
    c2 = vx * vx + vy * vy
    if c2 <= c1: return math.hypot(px - bx, py - by)
    t = c1 / c2
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))

def signed_dist_poly_2d(x, y, poly):
    n = len(poly)
    md = min(dist_to_segment_2d(x, y, poly[i][0], poly[i][1], poly[(i + 1) % n][0], poly[(i + 1) % n][1]) for i in range(n))
    return -md if point_in_poly_2d(x, y, poly) else md

def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-12
    def intersect(p1, p2, a, b):
        x1, y1 = p1; x2, y2 = p2; x3, y3 = a; x4, y4 = b
        denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(denom) < 1e-15: return p2
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    output = list(subject)
    for i in range(len(clip)):
        a = clip[i]; b = clip[(i + 1) % len(clip)]
        inp = output; output = []
        if not inp: break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b): output.append(intersect(s, e, a, b))
                output.append(e)
            elif inside(s, a, b):
                output.append(intersect(s, e, a, b))
            s = e
    return output

def poly_area_2d(pts):
    if len(pts) < 3: return 0.0
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return abs(a) * 0.5

def ensure_ccw(tri):
    (x0, y0), (x1, y1), (x2, y2) = tri
    if (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0) < 0:
        return [tri[0], tri[2], tri[1]]
    return list(tri)

def run_sat_coplanar_audit(mesh_objs, eps_list=(0.004, 0.006), min_area=1e-5):
    tris = []
    for obj in mesh_objs:
        me = obj.data
        me.calc_loop_triangles()
        mw = obj.matrix_world
        mats = [m.name if m else "<NONE>" for m in me.materials]
        world_verts = [mw @ v.co for v in me.vertices]
        for lt in me.loop_triangles:
            vi0, vi1, vi2 = lt.vertices
            p0, p1, p2 = world_verts[vi0], world_verts[vi1], world_verts[vi2]
            cr = (p1 - p0).cross(p2 - p0)
            area = 0.5 * cr.length
            if area < 1e-7: continue
            n = cr.normalized()
            d = n.dot(p0)
            mat_name = mats[lt.material_index] if 0 <= lt.material_index < len(mats) else "<NONE>"
            tris.append({
                "idx": len(tris), "obj": obj.name, "mat": mat_name, "vids": (vi0, vi1, vi2),
                "pts": (p0, p1, p2), "n": n, "d": d, "area": area,
                "mn": Vector((min(p0.x, p1.x, p2.x), min(p0.y, p1.y, p2.y), min(p0.z, p1.z, p2.z))),
                "mx": Vector((max(p0.x, p1.x, p2.x), max(p0.y, p1.y, p2.y), max(p0.z, p1.z, p2.z))),
                "center": (p0 + p1 + p2) / 3.0,
            })

    max_eps = max(eps_list)
    cos_thresh = math.cos(math.radians(2.0))
    q_step = 0.04
    nbuckets = defaultdict(list)

    def canon_normal(n):
        if n.x < -1e-6 or (abs(n.x) <= 1e-6 and (n.y < -1e-6 or (abs(n.y) <= 1e-6 and n.z < 0))):
            return -n
        return n

    for t in tris:
        cn = canon_normal(t["n"])
        key = (int(round(cn.x / q_step)), int(round(cn.y / q_step)), int(round(cn.z / q_step)))
        nbuckets[key].append(t["idx"])

    results = {}
    for eps in eps_list:
        key = f"{int(round(eps * 1000))}mm"
        results[key] = {
            "diff_mat_same_facing": 0, "diff_mat_opp_facing": 0,
            "cross_obj_same_mat_same_facing": 0, "cross_obj_same_mat_opp_facing": 0,
            "same_obj_same_mat_same_facing": 0, "same_obj_same_mat_opp_facing": 0,
            "samples": {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []},
        }

    def test_pair(i, j):
        ti, tj = tris[i], tris[j]
        same_obj = (ti["obj"] == tj["obj"])
        if same_obj:
            v0, v1, v2 = ti["vids"]; u0, u1, u2 = tj["vids"]
            if v0 in (u0, u1, u2) or v1 in (u0, u1, u2) or v2 in (u0, u1, u2):
                return
        dot = ti["n"].dot(tj["n"])
        if abs(dot) < cos_thresh: return
        same_facing = dot > 0.0
        ni, di = ti["n"], ti["d"]; nj, dj = tj["n"], tj["d"]
        max_dist = max(
            abs(ni.dot(tj["pts"][0]) - di), abs(ni.dot(tj["pts"][1]) - di), abs(ni.dot(tj["pts"][2]) - di),
            abs(nj.dot(ti["pts"][0]) - dj), abs(nj.dot(ti["pts"][1]) - dj), abs(nj.dot(ti["pts"][2]) - dj),
        )
        if max_dist > max_eps: return
        ref = Vector((1.0, 0.0, 0.0)) if abs(ni.x) < 0.8 else Vector((0.0, 1.0, 0.0))
        bx = ni.cross(ref).normalized(); by = ni.cross(bx).normalized()
        p0 = ti["pts"][0]
        tri_i_2d = ensure_ccw([((p - p0).dot(bx), (p - p0).dot(by)) for p in ti["pts"]])
        tri_j_2d = ensure_ccw([((p - p0).dot(bx), (p - p0).dot(by)) for p in tj["pts"]])
        ov_area = poly_area_2d(clip_poly_2d(tri_j_2d, tri_i_2d))
        if ov_area < min_area: return
        same_mat = (ti["mat"] == tj["mat"])
        cat = "diff_mat" if not same_mat else ("cross_obj_same_mat" if not same_obj else "same_obj_same_mat")
        c_mid = 0.5 * (ti["center"] + tj["center"])
        uvz = world_to_uvz(c_mid)
        rec = {
            "obj_a": ti["obj"], "mat_a": ti["mat"], "obj_b": tj["obj"], "mat_b": tj["mat"],
            "same_facing": same_facing, "plane_dist_mm": round(max_dist * 1000.0, 3),
            "overlap_area_m2": round(ov_area, 5), "center_uvz": [round(x, 3) for x in uvz],
        }
        for eps in eps_list:
            if max_dist <= eps:
                key = f"{int(round(eps * 1000))}mm"
                suf = "same_facing" if same_facing else "opp_facing"
                results[key][f"{cat}_{suf}"] += 1
                if same_facing:
                    gkey = f"{ti['obj']}:{ti['mat']} <-> {tj['obj']}:{tj['mat']}"
                    results[key].setdefault(f"{cat}_same_facing_by_pair", defaultdict(int))[gkey] += 1
                    ps = results[key].setdefault(f"{cat}_pair_samples", defaultdict(list))
                    if len(ps[gkey]) < 2: ps[gkey].append(rec)
                    if len(results[key]["samples"][cat]) < 35:
                        results[key]["samples"][cat].append(rec)

    for k in nbuckets:
        nbuckets[k].sort(key=lambda idx: tris[idx]["mn"].x)
    bucket_keys = sorted(nbuckets.keys()); bucket_set = set(bucket_keys)

    def sweep_same(idxs):
        n = len(idxs)
        for a in range(n):
            ia = idxs[a]; ta = tris[ia]
            amx = ta["mx"].x + max_eps
            amy0, amy1 = ta["mn"].y - max_eps, ta["mx"].y + max_eps
            amz0, amz1 = ta["mn"].z - max_eps, ta["mx"].z + max_eps
            for b in range(a + 1, n):
                ib = idxs[b]; tb = tris[ib]
                if tb["mn"].x > amx: break
                if tb["mx"].y < amy0 or tb["mn"].y > amy1 or tb["mx"].z < amz0 or tb["mn"].z > amz1: continue
                test_pair(ia, ib)

    def sweep_two(idxs_a, idxs_b):
        nb = len(idxs_b)
        if nb == 0: return
        pref_mx = [0.0] * nb; cur = -1e18
        for k, ib in enumerate(idxs_b):
            mxv = tris[ib]["mx"].x
            if mxv > cur: cur = mxv
            pref_mx[k] = cur
        b_start = 0
        for ia in idxs_a:
            ta = tris[ia]
            amn_x, amx_x = ta["mn"].x - max_eps, ta["mx"].x + max_eps
            amy0, amy1 = ta["mn"].y - max_eps, ta["mx"].y + max_eps
            amz0, amz1 = ta["mn"].z - max_eps, ta["mx"].z + max_eps
            while b_start < nb and pref_mx[b_start] < amn_x: b_start += 1
            for b in range(b_start, nb):
                ib = idxs_b[b]; tb = tris[ib]
                if tb["mn"].x > amx_x: break
                if tb["mx"].x < amn_x or tb["mx"].y < amy0 or tb["mn"].y > amy1 or tb["mx"].z < amz0 or tb["mn"].z > amz1: continue
                test_pair(ia, ib)

    tested = set()
    for k in bucket_keys:
        sweep_same(nbuckets[k])
        kx, ky, kz = k
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if dx == 0 and dy == 0 and dz == 0: continue
                    nk = (kx + dx, ky + dy, kz + dz)
                    for cand in (nk, (-nk[0], -nk[1], -nk[2])):
                        if cand in bucket_set and cand != k:
                            bp = (k, cand) if k < cand else (cand, k)
                            if bp not in tested:
                                tested.add(bp)
                                sweep_two(nbuckets[bp[0]], nbuckets[bp[1]])

    for eps in eps_list:
        key = f"{int(round(eps * 1000))}mm"
        for cat in ("diff_mat", "cross_obj_same_mat", "same_obj_same_mat"):
            dk = f"{cat}_same_facing_by_pair"
            if dk in results[key]:
                results[key][dk] = dict(sorted(results[key][dk].items(), key=lambda kv: -kv[1]))
            pk = f"{cat}_pair_samples"
            if pk in results[key]:
                results[key][pk] = dict(results[key][pk])
    return len(tris), results

def check_glazing_blockage(mesh_objs):
    glass_obj = bpy.data.objects.get("Ext_Glass")
    if not glass_obj: return {"error": "Ext_Glass not found"}
    all_verts, all_polys, poly_meta = [], [], []
    for o in mesh_objs:
        if o.name == "Ext_Glass": continue
        mw = o.matrix_world
        mats = [m.name if m else "<NONE>" for m in o.data.materials]
        base = len(all_verts)
        for v in o.data.vertices: all_verts.append(mw @ v.co)
        for p in o.data.polygons:
            all_polys.append(tuple(base + vi for vi in p.vertices))
            poly_meta.append((o.name, mats[p.material_index]))
    bvh = BVHTree.FromPolygons(all_verts, all_polys)
    bm = bmesh.new(); bm.from_mesh(glass_obj.data); bm.faces.ensure_lookup_table()
    visited = set(); panes = []; mw = glass_obj.matrix_world
    for f in bm.faces:
        if f.index in visited: continue
        comp = []; stack = [f]; visited.add(f.index)
        while stack:
            cur = stack.pop(); comp.append(cur)
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf.index not in visited:
                        visited.add(nf.index); stack.append(nf)
        pts = [mw @ v.co for cf in comp for v in cf.verts]
        center = sum(pts, Vector((0, 0, 0))) / len(pts)
        lf = max(comp, key=lambda x: x.calc_area())
        n = (mw.to_3x3() @ lf.normal).normalized()
        if signed_dist_poly_2d((center - n * 0.35).x, (center - n * 0.35).y, FOOTPRINT_CCW) > \
           signed_dist_poly_2d((center + n * 0.35).x, (center + n * 0.35).y, FOOTPRINT_CCW):
            n = -n
        up = Vector((0, 0, 1)) if abs(n.z) <= 0.9 else Vector((1, 0, 0))
        tx = n.cross(up).normalized(); ty = tx.cross(n).normalized()
        us = [(p - center).dot(tx) for p in pts]; vs = [(p - center).dot(ty) for p in pts]
        w, h = max(us) - min(us), max(vs) - min(vs)
        sd_c = abs(signed_dist_poly_2d(center.x, center.y, FOOTPRINT_CCW))
        if sd_c < 0.40 and max(w, h) >= 0.40:
            panes.append((center, n, tx, ty, w, h))
    bm.free()

    blocked_in, blocked_out = [], []
    for idx, (c, n, tx, ty, w, h) in enumerate(panes):
        in_hits, out_hits = [], []
        for su in (-0.25, 0.0, 0.25):
            for sv in (-0.25, 0.0, 0.25):
                pt = c + tx * (su * w) + ty * (sv * h)
                ho = bvh.ray_cast(pt + n * 0.05, n, 0.60)
                if ho[0] is not None and ho[3] < 0.45:
                    out_hits.append((poly_meta[ho[2]][0], poly_meta[ho[2]][1], round(ho[3] + 0.05, 3)))
                hi = bvh.ray_cast(pt - n * 0.05, -n, 0.65)
                if hi[0] is not None:
                    in_hits.append((poly_meta[hi[2]][0], poly_meta[hi[2]][1], round(hi[3] + 0.05, 3)))
        uvz = [round(x, 2) for x in world_to_uvz(c)]
        if len(in_hits) >= 2: blocked_in.append({"pane_idx": idx, "uvz": uvz, "hits": in_hits[:4]})
        if len(out_hits) >= 2: blocked_out.append({"pane_idx": idx, "uvz": uvz, "hits": out_hits[:4]})
    return {
        "total_ext_window_panes": len(panes),
        "blocked_inward_count": len(blocked_in), "blocked_outward_count": len(blocked_out),
        "blocked_inward": blocked_in, "blocked_outward": blocked_out,
    }

def check_interior_protrusions():
    ext_verts, ext_polys = [], []
    for name in ("Ext_Shell", "Ext_Roof"):
        o = bpy.data.objects.get(name)
        if not o: continue
        mw = o.matrix_world; base = len(ext_verts)
        for v in o.data.vertices: ext_verts.append(mw @ v.co)
        for p in o.data.polygons: ext_polys.append(tuple(base + vi for vi in p.vertices))
    ext_bvh = BVHTree.FromPolygons(ext_verts, ext_polys)
    p_xy, p_roof, p_low = [], [], []
    for name in ("Int_Structure", "Int_Furnishings"):
        o = bpy.data.objects.get(name)
        if not o: continue
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            sd = signed_dist_poly_2d(w.x, w.y, FOOTPRINT_CCW)
            if sd > 0.005: p_xy.append({"obj": name, "outside_m": round(sd, 4), "uvz": [round(x, 3) for x in world_to_uvz(w)]})
            if ext_bvh.ray_cast(w + Vector((0, 0, 0.002)), Vector((0, 0, 1)), 20.0)[0] is None:
                p_roof.append({"obj": name, "uvz": [round(x, 3) for x in world_to_uvz(w)]})
            if w.z < 0.556:
                p_low.append({"obj": name, "z": round(w.z, 4), "uvz": [round(x, 3) for x in world_to_uvz(w)]})
    return {
        "xy_outside_footprint_verts": len(p_xy), "xy_samples": p_xy[:12],
        "above_roof_envelope_verts": len(p_roof), "roof_samples": p_roof[:12],
        "below_floor1_slab_verts": len(p_low), "below_samples": p_low[:12],
    }

def check_3f_ceiling_and_exposed_62dir():
    """62-direction spherical raycast from EVERY interior light checking for exposed SC_Brick / SC_SlateRoof / SC_Stucco indoors!"""
    verts, polys, pmeta = [], [], []
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name == "Ext_Glass": continue
        mw = o.matrix_world; mats = [m.name if m else "" for m in o.data.materials]
        base = len(verts)
        for v in o.data.vertices: verts.append(mw @ v.co)
        for p in o.data.polygons:
            polys.append(tuple(base + vi for vi in p.vertices))
            pmeta.append((o.name, mats[p.material_index]))
    bvh = BVHTree.FromPolygons(verts, polys)

    # 62 uniform spherical directions (Fibonacci + 26 cardinal/diagonal!)
    dirs_set = []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if dx == 0 and dy == 0 and dz == 0: continue
                dirs_set.append(Vector((dx, dy, dz)).normalized())
    ga = math.pi * (3.0 - math.sqrt(5.0))
    for k in range(36):
        z = 1.0 - 2.0 * (k + 0.5) / 36.0
        r = math.sqrt(max(0.0, 1.0 - z * z))
        th = ga * k
        dirs_set.append(Vector((r * math.cos(th), r * math.sin(th), z)).normalized())

    light_issues = []
    exposed_hits = []
    for o in bpy.data.objects:
        if o.type != "LIGHT": continue
        loc = o.matrix_world.translation
        hu = bvh.ray_cast(loc, Vector((0, 0, 1)), 15.0)
        if hu[0] is None:
            light_issues.append({"light": o.name, "issue": "no_roof_above"})
        elif pmeta[hu[2]][0] == "Ext_Roof":
            light_issues.append({"light": o.name, "issue": "hits_ext_roof", "uvz": [round(x, 2) for x in world_to_uvz(loc)]})
        for eye_off in (0.0, 0.8):
            eye = loc - Vector((0, 0, eye_off))
            for d in dirs_set:
                h = bvh.ray_cast(eye, d, 12.0)
                if h[0] is not None:
                    oname, mname = pmeta[h[2]]
                    if mname in ("SC_Brick", "SC_SlateRoof", "SC_Stucco"):
                        if signed_dist_poly_2d(h[0].x, h[0].y, FOOTPRINT_CCW) < -0.05:
                            exposed_hits.append({"from": o.name, "obj": oname, "mat": mname, "uvz": [round(x, 2) for x in world_to_uvz(h[0])]})
    has_3f_rstair = any("3F" in o.name and "RStair" in o.name for o in bpy.data.objects if o.type == "LIGHT")
    bump_count = sum(1 for m in bpy.data.materials
                     if m.use_nodes and m.node_tree and
                     any(n.type == "BSDF_PRINCIPLED" and n.inputs["Normal"].is_linked for n in m.node_tree.nodes))
    return {
        "directions_tested_per_light": len(dirs_set) * 2,
        "light_placement_issues": light_issues,
        "has_3f_rear_stair_light": has_3f_rstair,
        "exposed_exterior_material_hits": len(exposed_hits),
        "exposed_samples": exposed_hits[:15],
        "materials_with_bump_or_normal": bump_count,
        "total_materials": len(bpy.data.materials),
    }

def setup_cycles_metal(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.refresh_devices()
    try: prefs.compute_device_type = "METAL"
    except Exception: pass
    for d in prefs.devices: d.use = True
    scene.cycles.device = "GPU"
    scene.cycles.samples = 48
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.018
    scene.cycles.use_denoising = True
    scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    try: scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try: scene.view_settings.look = "AgX - Base Contrast"
    except Exception: pass
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("Audit_Daylight")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg  = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 0.65
    sky = nt.nodes.new("ShaderNodeTexSky"); sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(36.0); sky.sun_rotation = math.radians(225.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=180.0, location=(880.0, -267.0, -0.01))
    gnd = bpy.context.active_object; gnd.name = "__Audit_Ground"
    gm = bpy.data.materials.new("__Audit_Ground_Mat"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.20, 0.27, 0.16, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gnd.data.materials.append(gm)
    return world

def render_view(scene, cam_obj, out_dir, name, loc_uvz, tgt_uvz, lens=28.0, sun_rot=225.0, world=None):
    if world:
        sky = next((n for n in world.node_tree.nodes if n.type == "TEX_SKY"), None)
        if sky: sky.sun_rotation = math.radians(sun_rot)
    loc = uvz_to_world(*loc_uvz); tgt = uvz_to_world(*tgt_uvz)
    cam_obj.location = loc
    cam_obj.rotation_euler = (tgt - loc).normalized().to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens; cam_obj.data.clip_start = 0.05; cam_obj.data.clip_end = 500.0
    path = os.path.join(out_dir, f"{name}.png")
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f"[RENDER] {path}")
    return path

def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    audit_only = "--audit-only" in argv
    sinks_only = "--sinks-only" in argv

    sha = sha256_file(ASSET_PATH)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    scene = bpy.context.scene

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

    tri_count, sat = run_sat_coplanar_audit(mesh_objs, eps_list=(0.004, 0.006))
    protrusions = check_interior_protrusions()
    glazing = check_glazing_blockage(mesh_objs)
    c3 = check_3f_ceiling_and_exposed_62dir()

    report = {
        "asset_sha256": sha,
        "file_size_bytes": os.path.getsize(ASSET_PATH),
        "contract": {
            "scenes": [s.name for s in bpy.data.scenes],
            "collections": [c.name for c in bpy.data.collections],
            "cameras": [o.name for o in bpy.data.objects if o.type == "CAMERA"],
            "fonts": [f.name for f in bpy.data.fonts],
            "unpacked_images": [im.name for im in bpy.data.images if im.packed_file is None],
            "packed_images": [(im.name, list(im.size)) for im in bpy.data.images if im.packed_file is not None],
            "external_libs": [l.filepath for l in bpy.data.libraries],
            "light_count": len(lights), "bad_lights": bad_lights,
            "mesh_count": len(mesh_objs), "total_triangles": tri_count,
        },
        "sat_coplanar_audit": sat,
        "interior_protrusions": protrusions,
        "glazing_audit": glazing,
        "f3_and_materials": c3,
    }
    with open(AUDIT_JSON, "w") as f:
        json.dump(report, f, indent=2)

    print("=== R03 AUDIT SUMMARY ===")
    for eps_k in ("4mm", "6mm"):
        s = sat[eps_k]
        print(f"SAT {eps_k}: diff_mat={s['diff_mat_same_facing']} | cross_obj={s['cross_obj_same_mat_same_facing']} | same_obj={s['same_obj_same_mat_same_facing']}")
    print(f"PROTRUSIONS: xy={protrusions['xy_outside_footprint_verts']} | roof={protrusions['above_roof_envelope_verts']} | below_f1={protrusions['below_floor1_slab_verts']}")
    print(f"GLAZING: panes={glazing.get('total_ext_window_panes')} | in_blk={glazing.get('blocked_inward_count')} | out_blk={glazing.get('blocked_outward_count')}")
    print(f"3F/EXPOSED (62-dir x2): light_issues={len(c3['light_placement_issues'])} | has_3f_rstair={c3['has_3f_rear_stair_light']} | exposed_hits={c3['exposed_exterior_material_hits']} | bump_mats={c3['materials_with_bump_or_normal']}/{c3['total_materials']}")

    if audit_only:
        return

    world = setup_cycles_metal(scene)
    cam_d = bpy.data.cameras.new("__Audit_Cam")
    cam_o = bpy.data.objects.new("__Audit_Cam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    if sinks_only:
        for nm, loc, tgt, fl, sr in (
            ("int_04_1f_powder_hollow_sink", (11.2, 17.2, 1.65), (12.3, 16.1, 1.32), 24.0, 220.0),
            ("int_07_2f_bath_hollow_sinks",  (19.0, 25.4, 5.45), (15.8, 26.4, 4.90), 24.0, 220.0),
            ("int_13_3f_bath_hollow_sinks",  (15.2, 24.8, 8.70), (19.6, 25.6, 8.95), 22.0, 220.0),
        ):
            render_view(scene, cam_o, INT_DIR, nm, loc, tgt, fl, sr, world)
        return

    # Render complete targeted verification + overview suite covering ALL 7 R2 fixes!
    ext_views = [
        ("ext_01_front_hero_sw",      (-26.0, -6.0, 6.2),   (6.0, 14.5, 6.4),   32.0, 225.0),
        ("ext_02_rear_courtyard_se",  (32.0, -4.0, 5.8),    (14.5, 16.5, 5.8),  30.0, 130.0),
        ("ext_03_rear_dormer_close",  (24.5, 4.5, 9.8),     (13.8, 12.0, 9.5),  42.0, 130.0),  # Verifies R2-E01!
        ("ext_04_portal_close",       (-7.2, 11.4, 2.3),    (0.2, 14.88, 2.7),  38.0, 220.0),
    ]
    for nm, loc, tgt, fl, sr in ext_views:
        render_view(scene, cam_o, EXT_DIR, nm, loc, tgt, fl, sr, world)

    int_views = [
        ("int_01_1f_foyer_baseboards",   (5.4, 16.5, 1.90),  (0.8, 14.88, 1.80), 24.0, 220.0),  # Verifies R2-I05, R2-I06
        ("int_02_1f_greathall_lounge",   (5.8, 2.2, 1.70),   (5.4, 11.0, 1.65),  26.0, 220.0),  # Verifies R2-I05, R2-I06
        ("int_03_1f_kitchen_restored",   (26.2, 24.4, 1.85), (21.5, 29.2, 1.55), 22.0, 220.0),  # Verifies R2-I06!
        ("int_04_1f_powder_hollow_sink", (11.2, 17.2, 1.65), (12.3, 16.1, 1.32), 24.0, 220.0),  # Verifies R2-I04!
        ("int_05_2f_stair_seamless_flr", (2.4, 13.8, 5.65),  (10.6, 16.5, 5.25), 24.0, 220.0),  # Verifies R2-I05, R2-I06!
        ("int_06_2f_north_corr_seamless",(7.2, 18.2, 5.60),  (7.3, 28.8, 5.35),  24.0, 220.0),  # Verifies R2-I05!
        ("int_07_2f_bath_hollow_sinks",  (19.0, 25.4, 5.45), (15.8, 26.4, 4.90), 24.0, 220.0),  # Verifies R2-I04!
        ("int_08_3f_lounge_pillows",     (6.6, 14.8, 8.75),  (0.8, 14.9, 8.95),  24.0, 220.0),  # Verifies R2-I06!
        ("int_09_3f_bed303_nightstand",  (5.2, 9.2, 8.70),   (1.2, 5.8, 8.35),   24.0, 220.0),  # Verifies R2-I06!
        ("int_10_3f_landing_flush_drum", (6.5, 16.2, 8.90),  (13.2, 16.8, 8.95), 24.0, 220.0),  # Verifies R2-I02, R2-I05, R2-I06!
        ("int_11_3f_rear_stair_guarded", (11.6, 18.7, 8.85), (12.4, 21.8, 8.55), 22.0, 220.0),  # Verifies R2-I03, R2-I05!
        ("int_12_3f_north_corr_gable",   (7.2, 24.0, 8.85),  (7.2, 30.2, 9.55),  24.0, 220.0),  # Verifies R2-I01!
        ("int_13_3f_bath_hollow_sinks",  (15.2, 24.8, 8.70), (19.6, 25.6, 8.95), 22.0, 220.0),  # Verifies R2-I04!
    ]
    for nm, loc, tgt, fl, sr in int_views:
        render_view(scene, cam_o, INT_DIR, nm, loc, tgt, fl, sr, world)

if __name__ == "__main__":
    main()
