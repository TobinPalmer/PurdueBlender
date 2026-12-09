#!/usr/bin/env python3
"""
Independent Second-Pass Technical Audit & Cycles METAL Verification Probes (review_r01)
Reviewer: verifier-1 (Gemini, Independent Visual Reviewer #1)
Target:   Rank 196 - Faith West Community Center (massing_faith_west_community_center_84aa829) revision_r01
Asset:    modular/buildings/massing_faith_west_community_center_84aa829.blend
"""
from __future__ import annotations
import os
import json
import math
import time
import hashlib
from collections import defaultdict, Counter

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_faith_west_community_center_84aa829.blend"
MANIFEST_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/manifest.json"
EXPECTED_SHA = "53178ee83f2395e4eb433111b2a88ff79623319037a3611892c07f826beabb00"
EXPECTED_SCENE = "Building_massing_faith_west_community_center_84aa829"
EXPECTED_COLL = "Asset_massing_faith_west_community_center_84aa829"
EXPECTED_ROOT = "AssetRoot_massing_faith_west_community_center_84aa829"

OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_faith_west_community_center_84aa829/second_pass/review_r01"
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")

OX, OY = -704.9732, 2143.6076
THETA = math.radians(-2.98)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def l2w(u: float, v: float, z: float) -> Vector:
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))


def w2l(p: Vector) -> tuple[float, float, float]:
    dx, dy = p.x - OX, p.y - OY
    return (dx * COS_T + dy * SIN_T, -dx * SIN_T + dy * COS_T, p.z)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return 0.5 * abs(a)


def clip_poly_2d_by_tri(subject, clip_tri):
    (x0, y0), (x1, y1), (x2, y2) = clip_tri
    area2 = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
    if abs(area2) < 1e-14:
        return []
    if area2 < 0:
        clip_tri = [clip_tri[0], clip_tri[2], clip_tri[1]]
    output = list(subject)
    for i in range(3):
        if not output:
            return []
        ax, ay = clip_tri[i]
        bx, by = clip_tri[(i + 1) % 3]
        ex, ey = bx - ax, by - ay
        inp = output
        output = []
        s = inp[-1]
        s_in = (ex * (s[1] - ay) - ey * (s[0] - ax)) >= -1e-11
        for e in inp:
            e_in = (ex * (e[1] - ay) - ey * (e[0] - ax)) >= -1e-11
            if e_in:
                if not s_in:
                    dx, dy = e[0] - s[0], e[1] - s[1]
                    denom = ex * dy - ey * dx
                    if abs(denom) > 1e-16:
                        t = (ex * (ay - s[1]) - ey * (ax - s[0])) / denom
                        output.append((s[0] + t * dx, s[1] + t * dy))
                output.append(e)
            elif s_in:
                dx, dy = e[0] - s[0], e[1] - s[1]
                denom = ex * dy - ey * dx
                if abs(denom) > 1e-16:
                    t = (ex * (ay - s[1]) - ey * (ax - s[0])) / denom
                    output.append((s[0] + t * dx, s[1] + t * dy))
            s, s_in = e, e_in
    return output


def run_sat_coplanar_audit(mesh_objs, tolerances=(0.004, 0.006)):
    t0 = time.time()
    all_verts, all_tris_idx, tri_meta = [], [], []
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for obj in mesh_objs:
        ev = obj.evaluated_get(depsgraph)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        mw = obj.matrix_world
        mats = [m.name if m else "<NONE>" for m in obj.data.materials]
        base_v = len(all_verts)
        wverts = [mw @ v.co for v in me.vertices]
        all_verts.extend(wverts)
        for lt in me.loop_triangles:
            i0, i1, i2 = lt.vertices
            v0, v1, v2 = wverts[i0], wverts[i1], wverts[i2]
            cr = (v1 - v0).cross(v2 - v0)
            area2 = cr.length
            if area2 < 2e-7:
                continue
            n = cr / area2
            d = n.dot(v0)
            ref = Vector((1.0, 0.0, 0.0)) if abs(n.x) < 0.8 else Vector((0.0, 1.0, 0.0))
            t_u = n.cross(ref).normalized()
            t_v = n.cross(t_u).normalized()
            mat_name = mats[lt.material_index] if 0 <= lt.material_index < len(mats) else "<NONE>"
            all_tris_idx.append((base_v + i0, base_v + i1, base_v + i2))
            tri_meta.append((obj.name, mat_name, lt.polygon_index, v0, v1, v2, n, d, t_u, t_v))
        ev.to_mesh_clear()

    max_tol = max(tolerances)
    bvh = BVHTree.FromPolygons(all_verts, all_tris_idx, all_triangles=True, epsilon=max_tol + 0.001)
    pairs = bvh.overlap(bvh)

    res = {}
    for tol in tolerances:
        k = f"{int(round(tol * 1000))}mm"
        res[k] = {c: {"sameN": 0, "oppN": 0, "samples": []} for c in ("diff_mat", "cross_obj_same_mat", "same_obj_same_mat")}

    for i, j in pairs:
        if i >= j:
            continue
        obj_i, mat_i, poly_i, vi0, vi1, vi2, ni, di, tui, tvi = tri_meta[i]
        obj_j, mat_j, poly_j, vj0, vj1, vj2, nj, dj, tuj, tvj = tri_meta[j]
        if obj_i == obj_j and poly_i == poly_j:
            continue
        dot_n = ni.dot(nj)
        if abs(dot_n) < 0.9985:
            continue
        if min(abs(ni.dot(vj0) - di), abs(ni.dot(vj1) - di), abs(ni.dot(vj2) - di)) > max_tol:
            continue

        def proj2(v):
            dv = v - vi0
            return (dv.dot(tui), dv.dot(tvi))

        inter = clip_poly_2d_by_tri([proj2(vj0), proj2(vj1), proj2(vj2)], [(0.0, 0.0), proj2(vi1), proj2(vi2)])
        if len(inter) < 3:
            continue
        area = poly_area_2d(inter)
        if area < 1e-5:
            continue
        cx = sum(p[0] for p in inter) / len(inter)
        cy = sum(p[1] for p in inter) / len(inter)
        c3d = vi0 + tui * cx + tvi * cy
        sep = abs(nj.dot(c3d) - dj)
        if sep > max_tol:
            continue
        cat = "diff_mat" if mat_i != mat_j else ("cross_obj_same_mat" if obj_i != obj_j else "same_obj_same_mat")
        same_n = dot_n > 0.0
        uvz = w2l(c3d)
        for tol in tolerances:
            if sep <= tol:
                b = res[f"{int(round(tol * 1000))}mm"][cat]
                if same_n:
                    b["sameN"] += 1
                    if len(b["samples"]) < 15:
                        b["samples"].append({
                            "a": f"{obj_i}:{mat_i}", "b": f"{obj_j}:{mat_j}",
                            "sep_mm": round(sep * 1000.0, 2), "area_cm2": round(area * 10000.0, 2),
                            "uvz": [round(uvz[0], 2), round(uvz[1], 2), round(uvz[2], 2)],
                        })
                else:
                    b["oppN"] += 1

    return {"triangles_tested": len(tri_meta), "elapsed_s": round(time.time() - t0, 2), "results": res}


def check_normals_centroid(mesh_objs):
    closed_total = 0
    inv_total = 0
    by_obj = {}
    samples = []
    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.transform(mw)
        bm.faces.ensure_lookup_table()
        mats = [m.name if m else "<NONE>" for m in me.materials]
        visited = set()
        oc, oi = 0, 0
        for f in bm.faces:
            if f.index in visited:
                continue
            comp = []
            stack = [f]
            visited.add(f.index)
            while stack:
                cur = stack.pop()
                comp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            if not all(len(e.link_faces) == 2 for fc in comp for e in fc.edges):
                continue
            oc += 1
            closed_total += 1
            pts = [v.co for fc in comp for v in fc.verts]
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            vol = 0.0
            for fc in comp:
                v0 = fc.verts[0].co - c
                for k in range(1, len(fc.verts) - 1):
                    vol += v0.dot((fc.verts[k].co - c).cross(fc.verts[k + 1].co - c)) / 6.0
            if vol < -1e-8:
                oi += 1
                inv_total += 1
                if len(samples) < 20:
                    uvz = w2l(c)
                    samples.append({"obj": obj.name, "mat": mats[comp[0].material_index], "uvz": [round(x, 2) for x in uvz]})
        bm.free()
        by_obj[obj.name] = {"closed": oc, "inverted": oi}
    return {"closed_total": closed_total, "inverted_total": inv_total, "by_obj": by_obj, "samples": samples}


def check_floating_groups(mesh_objs):
    support_v, support_p = [], []
    v_off = 0
    furn_objs = []
    for obj in mesh_objs:
        nl = obj.name.lower()
        if any(k in nl for k in ("furn", "prop", "decor", "patio", "play", "sign", "equip", "fixture", "light")):
            furn_objs.append(obj)
        else:
            mw = obj.matrix_world
            me = obj.data
            for v in me.vertices:
                support_v.append(mw @ v.co)
            for p in me.polygons:
                support_p.append([vi + v_off for vi in p.vertices])
            v_off += len(me.vertices)
    if not support_p or not furn_objs:
        return {"furn_objs": [o.name for o in furn_objs], "floating_gt_18mm": 0, "samples": []}

    sbvh = BVHTree.FromPolygons(support_v, support_p)
    floating = []
    for obj in furn_objs:
        mw = obj.matrix_world
        me = obj.data
        mats = [m.name if m else "<NONE>" for m in me.materials]
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        visited = set()
        comps = []
        for f in bm.faces:
            if f.index in visited:
                continue
            comp = []
            stack = [f]
            visited.add(f.index)
            while stack:
                cur = stack.pop()
                comp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            wpts = [mw @ v.co for fc in comp for v in fc.verts]
            mn = Vector((min(p.x for p in wpts), min(p.y for p in wpts), min(p.z for p in wpts)))
            mx = Vector((max(p.x for p in wpts), max(p.y for p in wpts), max(p.z for p in wpts)))
            mc = Counter(mats[fc.material_index] if fc.material_index < len(mats) else "<NONE>" for fc in comp)
            comps.append({"mn": mn, "mx": mx, "wpts": wpts, "mat": mc.most_common(1)[0][0]})
        bm.free()

        n_c = len(comps)
        parent = list(range(n_c))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb

        CELL = 0.5
        PAD = 0.025
        ch = defaultdict(list)
        for idx, cp in enumerate(comps):
            mn, mx = cp["mn"], cp["mx"]
            for ix in range(int(math.floor((mn.x - PAD) / CELL)), int(math.floor((mx.x + PAD) / CELL)) + 1):
                for iy in range(int(math.floor((mn.y - PAD) / CELL)), int(math.floor((mx.y + PAD) / CELL)) + 1):
                    for iz in range(int(math.floor((mn.z - PAD) / CELL)), int(math.floor((mx.z + PAD) / CELL)) + 1):
                        ch[(ix, iy, iz)].append(idx)
        for ids in ch.values():
            L = len(ids)
            for a in range(L):
                ia = ids[a]
                mna, mxa = comps[ia]["mn"], comps[ia]["mx"]
                for b in range(a + 1, L):
                    ib = ids[b]
                    if find(ia) == find(ib):
                        continue
                    mnb, mxb = comps[ib]["mn"], comps[ib]["mx"]
                    if (mxa.x + PAD >= mnb.x and mxb.x + PAD >= mna.x and
                            mxa.y + PAD >= mnb.y and mxb.y + PAD >= mna.y and
                            mxa.z + PAD >= mnb.z and mxb.z + PAD >= mna.z):
                        union(ia, ib)
        groups = defaultdict(list)
        for idx in range(n_c):
            groups[find(idx)].append(idx)
        for gid, members in groups.items():
            all_pts = [p for m_i in members for p in comps[m_i]["wpts"]]
            step = max(1, len(all_pts) // 100)
            spts = all_pts[::step] + [
                min(all_pts, key=lambda p: p.z), max(all_pts, key=lambda p: p.z),
                min(all_pts, key=lambda p: p.x), max(all_pts, key=lambda p: p.x),
                min(all_pts, key=lambda p: p.y), max(all_pts, key=lambda p: p.y),
            ]
            best_d = 1e9
            for p in spts:
                _, _, _, d = sbvh.find_nearest(p)
                if d is not None and d < best_d:
                    best_d = d
                    if best_d <= 0.018:
                        break
            if best_d > 0.018:
                c = sum(all_pts, Vector((0, 0, 0))) / len(all_pts)
                uvz = w2l(c)
                floating.append({
                    "obj": obj.name, "mat": comps[members[0]]["mat"], "parts": len(members),
                    "gap_mm": round(best_d * 1000.0, 1),
                    "uvz": [round(uvz[0], 2), round(uvz[1], 2), round(uvz[2], 2)],
                })
    return {"furn_objs": [o.name for o in furn_objs], "floating_gt_18mm": len(floating), "samples": floating[:25]}


def setup_render(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.samples = 36
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 6
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        scene.view_settings.look = "None"

    w = bpy.data.worlds.new("_VerifierR196Sky")
    scene.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.80
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(220.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=240.0)
    me = bpy.data.meshes.new("_VerifierGround")
    bm.to_mesh(me)
    bm.free()
    gp = bpy.data.objects.new("_VerifierGround", me)
    gp.location = l2w(34.0, 40.0, -0.02)
    scene.collection.objects.link(gp)
    mat = bpy.data.materials.new("_VerifierGroundMat")
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.22, 0.10, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(mat)

    cam_d = bpy.data.cameras.new("_VerifierCam")
    cam = bpy.data.objects.new("_VerifierCam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam, sky


def render_probes():
    os.makedirs(RENDERS_DIR, exist_ok=True)
    scene = bpy.context.scene
    cam, sky = setup_render(scene)

    shots = [
        # Exterior independent probes
        ("r01_ext_01_sw_hero.png", (-24.0, -10.0, 22.0), (34.0, 42.0, 6.0), 32.0, 215.0, 0.0),
        ("r01_ext_02_east_rotunda_plaque.png", (71.0, 40.0, 3.2), (56.0, 45.0, 3.8), 38.0, 125.0, 0.0),
        ("r01_ext_03_fitness_curve_plaque.png", (10.0, 22.0, 3.2), (24.0, 35.0, 3.6), 36.0, 225.0, 0.0),
        ("r01_ext_04_cafe_patio_macro.png", (-6.0, 46.0, 3.0), (14.0, 64.0, 3.4), 32.0, 235.0, 0.0),
        # Interior independent probes targeting key defects
        ("r01_int_01_restroom_window_toilet.png", (47.5, 55.2, 1.65), (52.0, 56.5, 1.15), 22.0, 215.0, 0.35),
        ("r01_int_02_l2_apt_open_toilet.png", (42.0, 13.0, 5.65), (35.5, 4.0, 4.85), 20.0, 215.0, 0.35),
        ("r01_int_03_lobby_rotunda.png", (51.0, 46.5, 1.95), (39.0, 44.5, 1.65), 22.0, 215.0, 0.35),
        ("r01_int_04_study_lounge.png", (22.0, 65.5, 1.90), (35.5, 72.5, 1.55), 22.0, 215.0, 0.35),
    ]

    out_paths = []
    for fname, loc_uvz, tgt_uvz, lens, sun_az, exp in shots:
        sky.sun_rotation = math.radians(sun_az)
        scene.view_settings.exposure = exp
        loc = l2w(*loc_uvz)
        tgt = l2w(*tgt_uvz)
        cam.location = loc
        cam.rotation_euler = (tgt - loc).normalized().to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        cam.data.clip_start = 0.06
        cam.data.clip_end = 500.0
        out = os.path.join(RENDERS_DIR, fname)
        scene.render.filepath = out
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"[R196 PROBE] {fname} ({time.time() - t0:.1f}s)")
        out_paths.append(out)
    return out_paths


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    sha = sha256_file(ASSET_PATH)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)

    scenes = [s.name for s in bpy.data.scenes]
    colls = [c.name for c in bpy.data.collections]
    root = bpy.data.objects.get(EXPECTED_ROOT)
    root_ok = (root is not None and root.type == "EMPTY" and root.location.length < 1e-6)
    sole_col = bpy.data.collections.get(EXPECTED_COLL)
    unparented = [o.name for o in bpy.data.objects if o != root and o.parent != root]
    stray = [o.name for o in bpy.data.objects if sole_col and o.name not in sole_col.objects]
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    light_objs = [o for o in bpy.data.objects if o.type == "LIGHT"]
    bad_lights = [l.name for l in light_objs if l.data.type not in ("AREA", "POINT") or l.visible_camera or l.visible_glossy or l.visible_transmission]
    unpacked_imgs = [i.name for i in bpy.data.images if i.packed_file is None]
    packed_imgs = [i.name for i in bpy.data.images if i.packed_file is not None]
    cams_pre = len(bpy.data.cameras)
    fonts_pre = len(bpy.data.fonts)
    libs_pre = len(bpy.data.libraries)

    flat_mats = [m.name for m in bpy.data.materials if not m.node_tree or len(m.node_tree.nodes) <= 2]
    all_v = [o.matrix_world @ v.co for o in mesh_objs for v in o.data.vertices]
    bounds = {
        "x": [round(min(p.x for p in all_v), 4), round(max(p.x for p in all_v), 4)],
        "y": [round(min(p.y for p in all_v), 4), round(max(p.y for p in all_v), 4)],
        "z": [round(min(p.z for p in all_v), 4), round(max(p.z for p in all_v), 4)],
    }

    sat = run_sat_coplanar_audit(mesh_objs)
    normals = check_normals_centroid(mesh_objs)
    floating = check_floating_groups(mesh_objs)
    probes = render_probes()

    report = {
        "building_id": "massing_faith_west_community_center_84aa829",
        "revision": "revision_r01",
        "asset_path": ASSET_PATH,
        "asset_sha256": sha,
        "sha256_matches_expected": sha == EXPECTED_SHA,
        "bounds": bounds,
        "contract": {
            "scenes": scenes, "collections": colls, "root_ok": root_ok,
            "unparented": unparented, "stray": stray,
            "cameras": cams_pre, "fonts": fonts_pre, "libs": libs_pre,
            "unpacked_imgs": unpacked_imgs, "packed_imgs": packed_imgs,
            "bad_lights": bad_lights, "lights_count": len(light_objs),
            "mesh_count": len(mesh_objs), "mesh_names": [o.name for o in mesh_objs],
            "total_verts": len(all_v),
        },
        "materials_total": len(bpy.data.materials),
        "flat_2node_materials": flat_mats,
        "sat": sat,
        "normals": normals,
        "floating": floating,
        "probes_rendered": probes,
    }
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)

    print("\n===== INDEPENDENT VERIFIER-1 R196 r01 AUDIT SUMMARY =====")
    print(f"SHA match: {report['sha256_matches_expected']} ({sha})")
    print(f"Contract: scenes={scenes}, colls={colls}, root_ok={root_ok}, cams={cams_pre}, fonts={fonts_pre}, unpacked={len(unpacked_imgs)}, packed={len(packed_imgs)}, bad_lights={len(bad_lights)}, lights={len(light_objs)}, meshes={len(mesh_objs)}")
    print(f"Materials: total={report['materials_total']}, flat_2node={len(flat_mats)}")
    for k in ("4mm", "6mm"):
        r = sat["results"][k]
        print(f"SAT {k}: diff={r['diff_mat']['sameN']}/{r['diff_mat']['oppN']} | cross={r['cross_obj_same_mat']['sameN']}/{r['cross_obj_same_mat']['oppN']} | same={r['same_obj_same_mat']['sameN']}/{r['same_obj_same_mat']['oppN']}")
    print(f"Closed shells: {normals['closed_total']}, inverted={normals['inverted_total']}")
    print(f"Floating furn >18mm: {floating['floating_gt_18mm']} samples={floating['samples'][:5]}")
    print(f"Saved report to {REPORT_PATH}")


if __name__ == "__main__":
    main()
