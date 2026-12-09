"""Fresh-open technical audit + Cycles Metal GPU render suite for R196 Faith West Community Center revision_r02.

Uses @verifier-1's EXACT BVH SAT (4mm & 6mm), centroid-referenced outward normals, and AABB-grouped
floating-furniture (>18mm to sbvh) algorithms, plus blocked exterior glazing, flat-shader, and mirrored-UV checks.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import time
from collections import Counter, defaultdict
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
ASSET_ID = "massing_faith_west_community_center_84aa829"
BLEND_PATH = REPO / "modular/buildings" / f"{ASSET_ID}.blend"
OUT_DIR = REPO / "audit" / ASSET_ID / "second_pass" / "revision_r02"

ORIGIN = Vector((-704.9732, 2143.6076, 0.0))
THETA = math.radians(-2.98)
U_AXIS = Vector((math.cos(THETA), math.sin(THETA), 0.0))
V_AXIS = Vector((-math.sin(THETA), math.cos(THETA), 0.0))


def l2w(u: float, v: float, z: float) -> Vector:
    return ORIGIN + U_AXIS * u + V_AXIS * v + Vector((0.0, 0.0, z))


def w2l(p: Vector) -> tuple[float, float, float]:
    d = p - ORIGIN
    return (d.dot(U_AXIS), d.dot(V_AXIS), p.z)


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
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
    return abs(a) * 0.5


def clip_poly_2d_by_tri(subj, clip_tri):
    def cross(a, b, p):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])

    if cross(clip_tri[0], clip_tri[1], clip_tri[2]) < 0.0:
        clip_tri = [clip_tri[0], clip_tri[2], clip_tri[1]]
    output = list(subj)
    for i in range(3):
        a = clip_tri[i]
        b = clip_tri[(i + 1) % 3]
        inp = output
        output = []
        if not inp:
            break
        s = inp[-1]
        s_in = cross(a, b, s) >= -1e-9
        for e in inp:
            e_in = cross(a, b, e) >= -1e-9
            if e_in:
                if not s_in:
                    ds = cross(a, b, s)
                    de = cross(a, b, e)
                    t = ds / (ds - de) if abs(ds - de) > 1e-12 else 0.0
                    output.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
                output.append(e)
            elif s_in:
                ds = cross(a, b, s)
                de = cross(a, b, e)
                t = ds / (ds - de) if abs(ds - de) > 1e-12 else 0.0
                output.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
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
    closed_total, inv_total = 0, 0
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
            closed_total += 1
            pts = [v.co for fc in comp for v in fc.verts]
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            vol = 0.0
            for fc in comp:
                v0 = fc.verts[0].co - c
                for k in range(1, len(fc.verts) - 1):
                    vol += v0.dot((fc.verts[k].co - c).cross(fc.verts[k + 1].co - c)) / 6.0
            if vol < -1e-8:
                inv_total += 1
                if len(samples) < 15:
                    uvz = w2l(c)
                    samples.append({"obj": obj.name, "mat": mats[comp[0].material_index], "uvz": [round(x, 2) for x in uvz]})
        bm.free()
    return {"closed_total": closed_total, "inverted_total": inv_total, "samples": samples}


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

        CELL, PAD = 0.5, 0.025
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
                cA = comps[ia]
                for b in range(a + 1, L):
                    ib = ids[b]
                    cB = comps[ib]
                    if (cA["mn"].x <= cB["mx"].x + PAD and cA["mx"].x >= cB["mn"].x - PAD and
                        cA["mn"].y <= cB["mx"].y + PAD and cA["mx"].y >= cB["mn"].y - PAD and
                        cA["mn"].z <= cB["mx"].z + PAD and cA["mx"].z >= cB["mn"].z - PAD):
                        union(ia, ib)

        groups = defaultdict(list)
        for idx in range(n_c):
            groups[find(idx)].append(comps[idx])

        for grp in groups.values():
            best_d = 1e9
            gpts = []
            for cp in grp:
                gpts.extend(cp["wpts"])
            for p in gpts:
                _, _, _, d = sbvh.find_nearest(p)
                if d is not None and d < best_d:
                    best_d = d
                    if best_d <= 0.018:
                        break
            if best_d > 0.018:
                c = sum(gpts, Vector((0, 0, 0))) / len(gpts)
                uvz = w2l(c)
                floating.append({
                    "obj": obj.name, "mat": grp[0]["mat"],
                    "gap_mm": round(best_d * 1000.0, 1),
                    "uvz": [round(uvz[0], 2), round(uvz[1], 2), round(uvz[2], 2)],
                })

    floating.sort(key=lambda x: -x["gap_mm"])
    return {"furn_objs": [o.name for o in furn_objs], "floating_gt_18mm": len(floating), "samples": floating[:20]}


def check_blocked_glazing(mesh_objs):
    glass_obj = bpy.data.objects.get("FW_Glazing")
    if not glass_obj:
        return {"panes_tested": 0, "blocked": 0, "samples": []}
    opaque_v, opaque_p = [], []
    v_off = 0
    for obj in mesh_objs:
        if "Glazing" in obj.name:
            continue
        mw = obj.matrix_world
        me = obj.data
        for v in me.vertices:
            opaque_v.append(mw @ v.co)
        for p in me.polygons:
            opaque_p.append([vi + v_off for vi in p.vertices])
        v_off += len(me.vertices)
    obvh = BVHTree.FromPolygons(opaque_v, opaque_p)
    mw = glass_obj.matrix_world
    nmat = mw.to_3x3().inverted().transposed()
    tested, blocked, samples = 0, 0, []
    for p in glass_obj.data.polygons:
        if p.area < 0.08:
            continue
        n_w = (nmat @ p.normal).normalized()
        if abs(n_w.z) > 0.5:
            continue
        tested += 1
        c_w = mw @ p.center
        hit1 = obvh.ray_cast(c_w + n_w * 0.04, n_w, 0.22)
        hit2 = obvh.ray_cast(c_w - n_w * 0.04, -n_w, 0.22)
        if hit1[0] is not None and hit2[0] is not None:
            blocked += 1
            if len(samples) < 15:
                uvz = w2l(c_w)
                samples.append({"uvz": [round(x, 2) for x in uvz], "d1": round(hit1[3], 3), "d2": round(hit2[3], 3)})
    return {"panes_tested": tested, "blocked": blocked, "samples": samples}


def check_shaders_and_uvs():
    flat_shaders = []
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            flat_shaders.append(m.name)
        elif len(m.node_tree.nodes) <= 2:
            flat_shaders.append(m.name)
    missing_imgs = [im.name for im in bpy.data.images if im.source == "FILE" and not im.packed_file]
    mirrored_panels = []
    for obj in bpy.data.objects:
        if obj.type != "MESH" or not obj.data.uv_layers:
            continue
        uvl = obj.data.uv_layers.active.data
        mw = obj.matrix_world
        mats = [m.name if m else "" for m in obj.data.materials]
        for p in obj.data.polygons:
            mn = mats[p.material_index] if p.material_index < len(mats) else ""
            if not mn.startswith("Tex_") or len(p.loop_indices) != 4:
                continue
            pts = [mw @ obj.data.vertices[obj.data.loops[li].vertex_index].co for li in p.loop_indices]
            uvs = [uvl[li].uv for li in p.loop_indices]
            e1, e2 = pts[1] - pts[0], pts[3] - pts[0]
            nw = e1.cross(e2)
            if nw.length < 1e-6 or abs(nw.normalized().z) > 0.5:
                continue
            # Check horizontal right-vector (up x normal) aligns with +U!
            right = Vector((0, 0, 1)).cross(nw.normalized())
            du_vec = (pts[1] - pts[0]) if abs(uvs[1].x - uvs[0].x) > 0.5 else (pts[3] - pts[0])
            du_sign = (uvs[1].x - uvs[0].x) if abs(uvs[1].x - uvs[0].x) > 0.5 else (uvs[3].x - uvs[0].x)
            if right.dot(du_vec) * du_sign < 0:
                mirrored_panels.append({"obj": obj.name, "mat": mn, "uvz": [round(x, 2) for x in w2l(mw @ p.center)]})
    return {
        "total_materials": len(bpy.data.materials),
        "flat_2node_shaders": flat_shaders,
        "missing_unpacked_images": missing_imgs,
        "mirrored_tex_panels": mirrored_panels,
    }


def setup_cycles_render(res_x=1280, res_y=720, samples=48, exposure=0.0):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    sc.cycles.device = "GPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = exposure

    world = bpy.data.worlds.new("AuditSky")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(215.0)
    sky.air_density = 1.0
    sky.aerosol_density = 1.0
    bg.inputs["Strength"].default_value = 0.09
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_ground_plane():
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=240.0)
    me = bpy.data.meshes.new("_AuditGround")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new("_AuditGround", me)
    obj.location = l2w(35.0, 40.0, -0.02)
    bpy.context.scene.collection.objects.link(obj)
    m = bpy.data.materials.new("_AuditGrass")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.14, 0.22, 0.08, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.90
    obj.data.materials.append(m)
    return obj


def render_shot(cam, name: str, pos_l, tgt_l, lens=28.0, exposure=0.0, res_x=1280, res_y=720, samples=48):
    sc = bpy.context.scene
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.cycles.samples = samples
    sc.view_settings.exposure = exposure
    cam.data.lens = lens
    cam.data.clip_start = 0.05
    cam.data.clip_end = 600.0
    p = l2w(*pos_l)
    t = l2w(*tgt_l)
    cam.location = p
    cam.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
    out_p = OUT_DIR / f"{name}.png"
    sc.render.filepath = str(out_p)
    bpy.ops.render.render(write_still=True)
    return out_p.name


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    blend_sha = sha256_file(BLEND_PATH)
    blend_mtime = BLEND_PATH.stat().st_mtime

    colls = [c.name for c in bpy.data.collections]
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]

    xs, ys, zs = [], [], []
    for o in mesh_objs:
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            xs.append(w.x); ys.append(w.y); zs.append(w.z)

    sat = run_sat_coplanar_audit(mesh_objs, (0.004, 0.006))
    normals = check_normals_centroid(mesh_objs)
    floating = check_floating_groups(mesh_objs)
    glazing = check_blocked_glazing(mesh_objs)
    shaders = check_shaders_and_uvs()

    vis_lights = sum(1 for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission)
    report = {
        "asset_id": ASSET_ID,
        "revision": "revision_r02",
        "blend_sha256": blend_sha,
        "blend_bytes": BLEND_PATH.stat().st_size,
        "collections": colls,
        "mesh_objects": len(mesh_objs),
        "lights": len(lights),
        "visible_lights": vis_lights,
        "world_bounds": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
        },
        "sat": sat,
        "normals": normals,
        "floating": floating,
        "glazing": glazing,
        "shaders": shaders,
    }
    (OUT_DIR / "audit_report.json").write_text(json.dumps(report, indent=2))
    print("=== R196 REVISION_R02 AUDIT SUMMARY ===")
    print(f"SHA-256: {blend_sha}")
    print(f"SAT 4mm sameN: diff={sat['results']['4mm']['diff_mat']['sameN']}, cross={sat['results']['4mm']['cross_obj_same_mat']['sameN']}, same={sat['results']['4mm']['same_obj_same_mat']['sameN']}")
    print(f"SAT 6mm sameN: diff={sat['results']['6mm']['diff_mat']['sameN']}, cross={sat['results']['6mm']['cross_obj_same_mat']['sameN']}, same={sat['results']['6mm']['same_obj_same_mat']['sameN']}")
    print(f"Normals: closed={normals['closed_total']}, inverted={normals['inverted_total']}")
    print(f"Floating (>18mm): {floating['floating_gt_18mm']}")
    print(f"Blocked glazing: {glazing['blocked']} / {glazing['panes_tested']}")
    print(f"Flat shaders: {len(shaders['flat_2node_shaders'])}, Missing imgs: {len(shaders['missing_unpacked_images'])}, Mirrored Tex: {len(shaders['mirrored_tex_panels'])}, Visible lights: {vis_lights}/{len(lights)}")
    if sat['results']['6mm']['diff_mat']['samples']:
        print("SAT 6mm diff_mat samples:", sat['results']['6mm']['diff_mat']['samples'][:5])
    if sat['results']['6mm']['same_obj_same_mat']['samples']:
        print("SAT 6mm same_obj samples:", sat['results']['6mm']['same_obj_same_mat']['samples'][:5])
    if floating['samples']:
        print("Floating samples:", floating['samples'][:8])
    if glazing['samples']:
        print("Blocked glazing samples:", glazing['samples'][:8])
    if shaders['mirrored_tex_panels']:
        print("Mirrored Tex samples:", shaders['mirrored_tex_panels'][:5])

    if os.environ.get("AUDIT_ONLY") == "1":
        return

    # Full fresh post-save render suite!
    setup_cycles_render(res_x=1280, res_y=720, samples=48, exposure=0.0)
    add_ground_plane()
    cam_data = bpy.data.cameras.new("AuditCam")
    cam = bpy.data.objects.new("AuditCam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam

    rendered = []
    # --- EXTERIOR SHOTS ---
    ext_shots = [
        ("ext_01_hero_sw", (-22.0, 22.0, 14.0), (30.0, 44.0, 6.5), 26.0, 0.0),
        ("ext_02_hero_se", (104.0, 20.0, 15.0), (48.0, 38.0, 6.5), 26.0, 0.0),
        ("ext_03_hero_ne", (96.0, 96.0, 16.0), (44.0, 52.0, 6.5), 26.0, 0.0),
        ("ext_04_hero_nw", (-26.0, 100.0, 16.0), (26.0, 62.0, 6.0), 26.0, 0.0),
        ("ext_05_cafe_patio_closeup", (-6.0, 50.0, 3.2), (10.5, 62.5, 2.8), 28.0, 0.0),
        ("ext_06_fitness_curved_closeup", (6.0, 24.0, 3.8), (22.0, 34.0, 3.2), 30.0, 0.0),
        ("ext_07_east_rotunda_closeup", (72.0, 46.6, 3.8), (53.5, 46.6, 3.2), 32.0, 0.0),
        ("ext_08_sw_balcony_playground", (6.0, 2.0, 6.0), (32.5, 11.0, 5.5), 28.0, 0.0),
        ("ext_09_aerial_overview", (-18.0, -12.0, 58.0), (36.0, 42.0, 4.0), 28.0, -0.08),
    ]
    for nm, pos, tgt, lens, exp in ext_shots:
        rendered.append(render_shot(cam, nm, pos, tgt, lens=lens, exposure=exp, res_x=1280, res_y=720, samples=32))

    # --- INTERIOR SHOTS (EXPOSURE = +0.25, 36 SAMPLES) ---
    int_shots = [
        ("int_01_cafe_literato", (3.2, 66.2, 1.75), (15.5, 76.0, 1.50), 22.0, 0.25),
        ("int_02_gymnasium", (17.2, 44.5, 2.10), (31.0, 59.5, 2.40), 20.0, 0.20),
        ("int_03_fitness_center", (20.2, 30.5, 1.75), (29.5, 38.5, 2.00), 21.0, 0.20),
        ("int_04_lobby_main", (51.5, 46.6, 1.75), (40.5, 46.6, 1.70), 22.0, 0.25),
        ("int_04b_lobby_rotunda_childcare", (48.0, 42.0, 1.80), (41.2, 31.0, 1.70), 21.0, 0.25),
        ("int_05_study_lounge_fireplace", (26.5, 64.8, 1.70), (32.5, 73.2, 1.75), 21.0, 0.25),
        ("int_06_preschool_classroom", (35.5, 12.2, 1.65), (44.0, 19.5, 1.25), 22.0, 0.20),
        ("int_07_mpr_room", (46.5, 66.5, 1.75), (55.5, 75.5, 1.40), 22.0, 0.20),
        ("int_08_l1_restroom_womens", (47.2, 55.6, 1.60), (50.8, 56.6, 1.25), 20.0, 0.25),
        ("int_08b_l1_restroom_mens", (47.2, 59.1, 1.60), (50.8, 60.2, 1.25), 20.0, 0.25),
        ("int_09_l2_apt_sw_living", (35.0, 15.2, 5.55), (41.5, 8.0, 5.10), 21.0, 0.25),
        ("int_10_l2_apt_sw_bedroom", (39.6, 5.2, 5.50), (35.8, 2.5, 4.90), 21.0, 0.30),
        ("int_10b_l2_apt_sw_bath", (41.2, 5.2, 5.50), (43.5, 2.4, 4.95), 20.0, 0.30),
        ("int_11_l2_corridor_troffers", (44.2, 20.0, 5.55), (44.2, 56.0, 5.45), 22.0, 0.30),
        ("int_12_se_laundry_lounge_l2", (60.2, 31.8, 5.55), (65.6, 29.4, 5.10), 21.0, 0.25),
        ("int_13_stairwell_south", (60.0, 25.6, 5.60), (63.4, 27.6, 5.10), 20.0, 0.30),
    ]
    for nm, pos, tgt, lens, exp in int_shots:
        rendered.append(render_shot(cam, nm, pos, tgt, lens=lens, exposure=exp, res_x=1280, res_y=720, samples=32))

    # --- 3 ARCHITECTURAL FLOORPLAN CUTAWAYS (L1, L2, L3) ---
    # Temporarily hide upper levels / ceilings for crisp architectural dollhouse views
    def hide_by_z(z_cut: float):
        saved = []
        for o in mesh_objs:
            if o.name in ("FW_Roof_And_RTUs", "FW_Ceilings_L2_L4", "FW_Ceiling_L1"):
                o.hide_render = True
                saved.append(o)
        # Clip geometry cleanly via temporary boolean or simply hide upper furniture & ceilings + use camera clip_start?
        # Even cleaner: hide upper floor furniture & hide roof/ceilings and slice exterior walls via object copy!
        return saved

    # Use clean vertical BMesh bisection on a temporary duplicate scene or simply cut copies in-memory (NEVER saved!)
    cut_specs = [
        ("int_00a_cutaway_l1", 2.95, (35.0, 40.0, 82.0), (35.0, 41.5, 1.0)),
        ("int_00b_cutaway_l2", 6.60, (42.0, 38.0, 82.0), (42.0, 40.5, 4.2)),
        ("int_00c_cutaway_l3", 9.80, (42.0, 38.0, 86.0), (42.0, 40.5, 7.4)),
    ]
    for nm, z_cut, pos, tgt in cut_specs:
        bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
        setup_cycles_render(res_x=1280, res_y=960, samples=32, exposure=-0.10)
        add_ground_plane()
        for o in [ob for ob in bpy.data.objects if ob.type == "MESH" and ob.name != "_AuditGround"]:
            if o.name in ("FW_Roofs_And_HVAC", "FW_Ceilings_L2_L4") or (z_cut < 4.0 and o.name in ("FW_Ceiling_L1", "FW_Furniture_L2", "FW_Furniture_L3", "FW_Furniture_L4")):
                o.hide_render = True
                continue
            if 4.0 <= z_cut < 7.0 and o.name in ("FW_Furniture_L3", "FW_Furniture_L4"):
                o.hide_render = True
                continue
            if z_cut >= 7.0 and o.name == "FW_Furniture_L4":
                o.hide_render = True
                continue
            bm = bmesh.new()
            bm.from_mesh(o.data)
            mw = o.matrix_world
            mwi = mw.inverted()
            # Remove faces wholly above z_cut, and bisect crossing faces cleanly at z_cut!
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            p_co = mwi @ Vector((0.0, 0.0, z_cut))
            p_no = (mwi.to_3x3() @ Vector((0.0, 0.0, 1.0))).normalized()
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p_co, plane_no=p_no, clear_outer=True, clear_inner=False)
            bm.to_mesh(o.data)
            bm.free()
            o.data.update()
        cam_d2 = bpy.data.cameras.new("CutCam")
        cam2 = bpy.data.objects.new("CutCam", cam_d2)
        bpy.context.scene.collection.objects.link(cam2)
        bpy.context.scene.camera = cam2
        rendered.append(render_shot(cam2, nm, pos, tgt, lens=20.0, exposure=-0.10, res_x=1280, res_y=960, samples=32))

    stale = sum(1 for fn in rendered if (OUT_DIR / fn).stat().st_mtime < blend_mtime)
    meta = {
        "asset_id": ASSET_ID,
        "revision": "revision_r02",
        "blend_sha256": blend_sha,
        "render_count": len(rendered),
        "stale_renders": stale,
        "renders": rendered,
        "audit_summary": {
            "sat_4mm_sameN": [sat["results"]["4mm"][k]["sameN"] for k in ("diff_mat", "cross_obj_same_mat", "same_obj_same_mat")],
            "sat_6mm_sameN": [sat["results"]["6mm"][k]["sameN"] for k in ("diff_mat", "cross_obj_same_mat", "same_obj_same_mat")],
            "inverted_closed_shells": normals["inverted_total"],
            "floating_gt_18mm": floating["floating_gt_18mm"],
            "blocked_glazing": glazing["blocked"],
            "flat_2node_shaders": len(shaders["flat_2node_shaders"]),
            "missing_images": len(shaders["missing_unpacked_images"]),
            "mirrored_tex_panels": len(shaders["mirrored_tex_panels"]),
            "visible_lights": vis_lights,
        },
    }
    (OUT_DIR / "metadata.json").write_text(json.dumps(meta, indent=2))
    print(f"RENDER SUITE COMPLETE: {len(rendered)} PNGs, stale={stale}")


if __name__ == "__main__":
    main()
