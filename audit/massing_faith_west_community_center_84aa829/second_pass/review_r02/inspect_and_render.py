#!/usr/bin/env python3
"""
Independent Second-Pass Technical Audit & Cycles METAL Verification Probes (review_r02)
Reviewer: verifier-1 (Gemini, Independent Visual Reviewer #1)
Target:   Rank 196 - Faith West Community Center (massing_faith_west_community_center_84aa829) revision_r02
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
EXPECTED_SHA = "7579d93ad9d9981880dac6c867efb9a7c0b69f06d1379ee706723e6d3498a458"
EXPECTED_SCENE = "Building_massing_faith_west_community_center_84aa829"
EXPECTED_COLL = "Asset_massing_faith_west_community_center_84aa829"
EXPECTED_ROOT = "AssetRoot_massing_faith_west_community_center_84aa829"

OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_faith_west_community_center_84aa829/second_pass/review_r02"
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


def ensure_ccw_2d(pts):
    a = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return pts if a >= 0.0 else list(reversed(pts))


def clip_poly_2d(subject, clip):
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

    output = list(subject)
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        inp = output
        output = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    output.append(intersect(s, e, a, b))
                output.append(e)
            elif inside(s, a, b):
                output.append(intersect(s, e, a, b))
            s = e
    return output


def run_sat_coplanar_audit(mesh_objs):
    t0 = time.time()
    all_verts = []
    all_tris = []
    tri_meta = []
    v_off = 0
    for oi, obj in enumerate(mesh_objs):
        me = obj.data
        me.calc_loop_triangles()
        mw = obj.matrix_world
        mats = [m.name if m else "<NONE>" for m in me.materials]
        for v in me.vertices:
            all_verts.append(mw @ v.co)
        for lt in me.loop_triangles:
            i0, i1, i2 = lt.vertices[0] + v_off, lt.vertices[1] + v_off, lt.vertices[2] + v_off
            v0, v1, v2 = all_verts[i0], all_verts[i1], all_verts[i2]
            cr = (v1 - v0).cross(v2 - v0)
            l2 = cr.length
            if l2 < 1e-9:
                continue
            n = cr / l2
            p = me.polygons[lt.polygon_index]
            mname = mats[p.material_index] if p.material_index < len(mats) else "<NONE>"
            all_tris.append((i0, i1, i2))
            tri_meta.append((oi, obj.name, mname, lt.polygon_index, v0, v1, v2, n))
        v_off += len(me.vertices)

    bvh = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True, epsilon=0.0065)
    pairs = bvh.overlap(bvh)

    res = {
        "4mm": {k: {"sameN": 0, "oppN": 0, "samples": []} for k in ("diff_mat", "cross_obj_same_mat", "same_obj_same_mat")},
        "6mm": {k: {"sameN": 0, "oppN": 0, "samples": []} for k in ("diff_mat", "cross_obj_same_mat", "same_obj_same_mat")},
    }
    for a, b in pairs:
        if a >= b:
            continue
        oi1, on1, m1, p1, v0, v1, v2, n1 = tri_meta[a]
        oi2, on2, m2, p2, u0, u1, u2, n2 = tri_meta[b]
        if oi1 == oi2 and p1 == p2:
            continue
        dotn = n1.dot(n2)
        if abs(dotn) < 0.995:
            continue
        d = max(abs((u0 - v0).dot(n1)), abs((u1 - v0).dot(n1)), abs((u2 - v0).dot(n1)))
        if d > 0.006:
            continue
        ex = (v1 - v0).normalized()
        ey = n1.cross(ex).normalized()
        q1 = ensure_ccw_2d([(0.0, 0.0), ((v1 - v0).dot(ex), (v1 - v0).dot(ey)), ((v2 - v0).dot(ex), (v2 - v0).dot(ey))])
        q2 = ensure_ccw_2d([((u - v0).dot(ex), (u - v0).dot(ey)) for u in (u0, u1, u2)])
        area = poly_area_2d(clip_poly_2d(q1, q2))
        if area < 1e-4:
            continue
        cat = "diff_mat" if m1 != m2 else ("cross_obj_same_mat" if oi1 != oi2 else "same_obj_same_mat")
        nk = "sameN" if dotn > 0 else "oppN"
        for thresh, tk in ((0.006, "6mm"), (0.004, "4mm")):
            if d <= thresh:
                res[tk][cat][nk] += 1
                if nk == "sameN" and len(res[tk][cat]["samples"]) < 15:
                    c = (v0 + v1 + v2) / 3.0
                    uvz = w2l(c)
                    res[tk][cat]["samples"].append({
                        "obj1": on1, "mat1": m1, "obj2": on2, "mat2": m2,
                        "dist_mm": round(d * 1000.0, 2), "area_m2": round(area, 5),
                        "uvz": [round(uvz[0], 2), round(uvz[1], 2), round(uvz[2], 2)],
                    })
    return {"triangles_tested": len(all_tris), "elapsed_s": round(time.time() - t0, 2), "results": res}


def check_normals_centroid(mesh_objs):
    closed_total = 0
    inverted_total = 0
    samples = []
    for obj in mesh_objs:
        mw = obj.matrix_world
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(mw)
        bm.faces.ensure_lookup_table()
        visited = set()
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
            closed = True
            seen_e = set()
            for fc in comp:
                for e in fc.edges:
                    if e.index not in seen_e:
                        seen_e.add(e.index)
                        if len(e.link_faces) != 2:
                            closed = False
                            break
                if not closed:
                    break
            if not closed:
                continue
            closed_total += 1
            pts = [v.co for fc in comp for v in fc.verts]
            cent = sum(pts, Vector((0, 0, 0))) / max(len(pts), 1)
            vol = 0.0
            for fc in comp:
                vs = [v.co - cent for v in fc.verts]
                for i in range(1, len(vs) - 1):
                    vol += vs[0].dot(vs[i].cross(vs[i + 1])) / 6.0
            if vol < -1e-7:
                inverted_total += 1
                if len(samples) < 20:
                    uvz = w2l(cent)
                    samples.append({"obj": obj.name, "faces": len(comp), "vol": round(vol, 7), "uvz": [round(uvz[0], 2), round(uvz[1], 2), round(uvz[2], 2)]})
        bm.free()
    return {"closed_total": closed_total, "inverted_total": inverted_total, "samples": samples}


def check_floating_groups(mesh_objs):
    furn_objs = []
    support_v, support_p = [], []
    v_off = 0
    for obj in mesh_objs:
        nm = obj.name.lower()
        if any(k in nm for k in ("furniture", "patio", "playground", "sign")):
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


def check_glazing_and_uvs(mesh_objs):
    # Check exterior glazing panes against exterior shell + interior walls within 0.35m
    glz_objs = [o for o in mesh_objs if "glaz" in o.name.lower() or "window" in o.name.lower()]
    wall_v, wall_p = [], []
    v_off = 0
    for o in mesh_objs:
        if any(k in o.name.lower() for k in ("wall", "shell", "brick", "siding", "partition")):
            mw = o.matrix_world
            for v in o.data.vertices:
                wall_v.append(mw @ v.co)
            for p in o.data.polygons:
                wall_p.append([vi + v_off for vi in p.vertices])
            v_off += len(o.data.vertices)
    wbvh = BVHTree.FromPolygons(wall_v, wall_p) if wall_p else None

    panes_tested = 0
    blocked = []
    for o in mesh_objs:
        mw = o.matrix_world
        me = o.data
        mats = [m.name if m else "" for m in me.materials]
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else ""
            if "glazing" not in mname.lower():
                continue
            panes_tested += 1
            if wbvh and len(p.vertices) >= 4:
                vs = [mw @ me.vertices[vi].co for vi in p.vertices]
                n = (mw.to_3x3() @ p.normal).normalized()
                u = vs[1] - vs[0]
                v = vs[3] - vs[0]
                hits = 0
                for a in (0.25, 0.5, 0.75):
                    for b in (0.25, 0.5, 0.75):
                        pt = vs[0] + u * a + v * b
                        h1 = wbvh.ray_cast(pt + n * 0.02, n, 0.30)
                        h2 = wbvh.ray_cast(pt - n * 0.02, -n, 0.30)
                        if h1[0] is not None or h2[0] is not None:
                            hits += 1
                if hits >= 6:
                    c = sum(vs, Vector((0, 0, 0))) / len(vs)
                    blocked.append({"obj": o.name, "mat": mname, "uvz": [round(x, 2) for x in w2l(c)]})

    # Mirrored image UVs
    img_mats = set()
    for m in bpy.data.materials:
        if m.node_tree:
            for nd in m.node_tree.nodes:
                if nd.type == "TEX_IMAGE" and nd.image is not None:
                    img_mats.add(m.name)
    uv_tot = 0
    uv_mir = []
    for o in mesh_objs:
        me = o.data
        uvl = me.uv_layers.active
        if not uvl:
            continue
        mats = [m.name if m else "" for m in me.materials]
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else ""
            if mname not in img_mats:
                continue
            uv_tot += 1
            if len(p.loop_indices) >= 3:
                uvs = [uvl.data[li].uv for li in p.loop_indices]
                a2 = sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y - uvs[(i + 1) % len(uvs)].x * uvs[i].y for i in range(len(uvs)))
                if a2 < -1e-6:
                    uv_mir.append({"obj": o.name, "mat": mname, "poly": p.index})
    return {
        "panes_tested": panes_tested,
        "blocked_count": len(blocked),
        "blocked_samples": blocked[:10],
        "uv_image_quads_total": uv_tot,
        "uv_image_quads_mirrored": len(uv_mir),
    }


def setup_render(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.samples = 40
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
        scene.view_settings.look = "AgX - None"
    except Exception:
        scene.view_settings.look = "None"

    w = bpy.data.worlds.new("_VerifierR196r02Sky")
    scene.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.28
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
        # Exterior independent probes (balanced Strength=0.28, exposure=0.0)
        ("r02_ext_01_sw_hero_fitness_cafe.png", (-18.0, 4.0, 14.0), (28.0, 42.0, 5.0), 30.0, 215.0, 0.0),
        ("r02_ext_02_east_rotunda_restrooms.png", (71.0, 46.0, 3.2), (55.0, 48.0, 3.6), 36.0, 125.0, 0.0),
        # Interior independent probes checking ALL critical/suspect spots from revision_r02
        ("r02_int_01_mpr_room.png", (49.0, 71.0, 1.75), (55.5, 76.0, 1.35), 24.0, 215.0, 0.35),
        ("r02_int_02_fitness_childcare_inside.png", (41.0, 32.5, 1.65), (38.0, 29.8, 1.35), 24.0, 215.0, 0.35),
        ("r02_int_03_mens_restroom_urinals_sinks.png", (51.5, 58.6, 1.55), (47.5, 60.2, 1.15), 22.0, 215.0, 0.35),
        ("r02_int_04_l2_apt_bath_tub_cage.png", (40.8, 4.8, 5.25), (42.8, 1.8, 4.75), 24.0, 215.0, 0.35),
        ("r02_int_05_l2_apt_kitchen_slit.png", (38.0, 10.2, 5.20), (35.5, 13.8, 5.15), 26.0, 215.0, 0.35),
        ("r02_int_06_se_laundry_ceiling_seam.png", (61.5, 29.0, 5.45), (65.0, 31.8, 5.85), 24.0, 215.0, 0.35),
        ("r02_int_07_stairwell_south_railing.png", (60.5, 27.6, 1.75), (62.5, 25.8, 1.45), 24.0, 215.0, 0.35),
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
        cam.data.clip_start = 0.05
        cam.data.clip_end = 500.0
        out = os.path.join(RENDERS_DIR, fname)
        scene.render.filepath = out
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"[R196 r02 PROBE] {fname} ({time.time() - t0:.1f}s)")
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
    glz_uv = check_glazing_and_uvs(mesh_objs)

    # Save report BEFORE rendering so audit numbers are immediately available
    report = {
        "building_id": "massing_faith_west_community_center_84aa829",
        "revision": "revision_r02",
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
        "glazing_and_uvs": glz_uv,
    }
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)

    print("\n===== INDEPENDENT VERIFIER-1 R196 r02 AUDIT SUMMARY =====")
    print(f"SHA match: {report['sha256_matches_expected']} ({sha})")
    print(f"Contract: scenes={scenes}, colls={colls}, root_ok={root_ok}, cams={cams_pre}, fonts={fonts_pre}, unpacked={len(unpacked_imgs)}, packed={len(packed_imgs)}, bad_lights={len(bad_lights)}, lights={len(light_objs)}, meshes={len(mesh_objs)}")
    print(f"Materials: total={report['materials_total']}, flat_2node={len(flat_mats)}")
    for k in ("4mm", "6mm"):
        r = sat["results"][k]
        print(f"SAT {k}: diff={r['diff_mat']['sameN']}/{r['diff_mat']['oppN']} | cross={r['cross_obj_same_mat']['sameN']}/{r['cross_obj_same_mat']['oppN']} | same={r['same_obj_same_mat']['sameN']}/{r['same_obj_same_mat']['oppN']}")
    print(f"Closed shells: {normals['closed_total']}, inverted={normals['inverted_total']}")
    print(f"Floating furn >18mm: {floating['floating_gt_18mm']} samples={floating['samples'][:5]}")
    print(f"Glazing: tested={glz_uv['panes_tested']}, blocked={glz_uv['blocked_count']}, uv_quads={glz_uv['uv_image_quads_total']}, mirrored={glz_uv['uv_image_quads_mirrored']}")

    probes = render_probes()
    report["probes_rendered"] = probes
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"Saved report + {len(probes)} probes to {REPORT_PATH}")


if __name__ == "__main__":
    main()
