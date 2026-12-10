"""Verifier-parity technical audit + Cycles METAL GPU render suite for R206 Fairway Cooperative revision_r02."""
from __future__ import annotations

import hashlib
import json
import math
import os
import time
from collections import defaultdict, deque
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
ASSET_ID = "massing_fairway_cooperative_2101b77"
BLEND_PATH = REPO / "modular/buildings" / f"{ASSET_ID}.blend"
REV_DIR = REPO / "audit" / ASSET_ID / "second_pass/revision_r02"
RENDER_DIR = REV_DIR / "renders"

ORIGIN = Vector((-1148.6409, 524.7750, 0.0))
U_AXIS = Vector((0.514994, -0.857194, 0.0)).normalized()
V_AXIS = Vector((0.857194, 0.514994, 0.0)).normalized()


def uv(u: float, v: float, z: float) -> Vector:
    return ORIGIN + U_AXIS * u + V_AXIS * v + Vector((0.0, 0.0, z))


def world_to_uvz(p: Vector) -> tuple[float, float, float]:
    d = p - ORIGIN
    return (d.dot(U_AXIS), d.dot(V_AXIS), p.z)


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def tri_overlap_area_2d(t1, t2) -> float:
    def cross2(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def poly_area(poly):
        a = 0.0
        for i in range(len(poly)):
            p, q = poly[i], poly[(i + 1) % len(poly)]
            a += p[0] * q[1] - q[0] * p[1]
        return abs(a) * 0.5

    if cross2(t1[0], t1[1], t1[2]) < 0:
        t1 = [t1[0], t1[2], t1[1]]
    if cross2(t2[0], t2[1], t2[2]) < 0:
        t2 = [t2[0], t2[2], t2[1]]
    out = list(t1)
    for i in range(3):
        cp1, cp2 = t2[i], t2[(i + 1) % 3]
        inp = out
        out = []
        if not inp:
            return 0.0
        s = inp[-1]
        for e in inp:
            if cross2(cp1, cp2, e) >= -1e-9:
                if cross2(cp1, cp2, s) < -1e-9:
                    dc = (cp1[0] - cp2[0], cp1[1] - cp2[1])
                    dp = (s[0] - e[0], s[1] - e[1])
                    n1 = cp1[0] * cp2[1] - cp1[1] * cp2[0]
                    n2 = s[0] * e[1] - s[1] * e[0]
                    den = dc[0] * dp[1] - dc[1] * dp[0]
                    if abs(den) > 1e-12:
                        out.append(((n1 * dp[0] - n2 * dc[0]) / den, (n1 * dp[1] - n2 * dc[1]) / den))
                out.append(e)
            elif cross2(cp1, cp2, s) >= -1e-9:
                dc = (cp1[0] - cp2[0], cp1[1] - cp2[1])
                dp = (s[0] - e[0], s[1] - e[1])
                n1 = cp1[0] * cp2[1] - cp1[1] * cp2[0]
                n2 = s[0] * e[1] - s[1] * e[0]
                den = dc[0] * dp[1] - dc[1] * dp[0]
                if abs(den) > 1e-12:
                    out.append(((n1 * dp[0] - n2 * dc[0]) / den, (n1 * dp[1] - n2 * dc[1]) / den))
            s = e
    return poly_area(out) if len(out) >= 3 else 0.0


def run_verifier_parity_audit() -> dict:
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    report = {
        "asset_id": ASSET_ID,
        "revision": "revision_r02",
        "blend_path": str(BLEND_PATH),
        "blend_bytes": BLEND_PATH.stat().st_size,
        "blend_sha256": sha256_file(BLEND_PATH),
        "blender_version": bpy.app.version_string,
        "scene_name": bpy.context.scene.name,
        "collections": [c.name for c in bpy.data.collections],
    }

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    report["mesh_count"] = len(mesh_objs)
    report["light_count"] = len(lights)
    report["visible_lights_count"] = sum(
        1 for o in lights if (o.visible_camera or o.visible_glossy or o.visible_transmission)
    )
    report["cameras_count"] = len(bpy.data.cameras)
    report["fonts_count"] = len(bpy.data.fonts)
    report["curves_count"] = len(bpy.data.curves)
    report["libs_count"] = len(bpy.data.libraries)

    # Packed images & filepath cleanliness
    imgs = list(bpy.data.images)
    report["images_total"] = len(imgs)
    report["images_packed"] = sum(1 for im in imgs if im.packed_file is not None)
    report["images_external_paths"] = [im.name for im in imgs if im.filepath not in ("", "//")]

    # Materials & flat 2-node shader check
    mats = list(bpy.data.materials)
    flat_mats = []
    for m in mats:
        if not m.use_nodes or len(m.node_tree.nodes) <= 2:
            flat_mats.append(m.name)
    report["materials_total"] = len(mats)
    report["flat_2node_shaders"] = flat_mats

    # World bounds, islands, closed-shell outward normals, non-manifold, UV mirroring & neg UV
    xs, ys, zs = [], [], []
    all_verts, all_tris, tri_meta = [], [], []
    islands_info = []
    closed_shells = 0
    inverted_shells = 0
    non_manifold_edges = 0
    mirrored_tex_panels = []
    neg_uv_visible = 0
    total_tris = 0

    for obj in mesh_objs:
        me = obj.data
        mw = obj.matrix_world
        for v in me.vertices:
            w = mw @ v.co
            xs.append(w.x); ys.append(w.y); zs.append(w.z)

        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        uv_layer = bm.loops.layers.uv.active

        # Non-manifold check & UV checks
        for e in bm.edges:
            if not e.is_manifold:
                non_manifold_edges += 1
        if uv_layer is not None:
            for f in bm.faces:
                mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else ""
                if len(f.loops) >= 3:
                    u0, v0 = f.loops[0][uv_layer].uv
                    u1, v1 = f.loops[1][uv_layer].uv
                    u2, v2 = f.loops[2][uv_layer].uv
                    area_uv = (u1 - u0) * (v2 - v0) - (v1 - v0) * (u2 - u0)
                    if area_uv < -1e-6:
                        neg_uv_visible += 1
                        if mn.startswith("Tex_"):
                            mirrored_tex_panels.append({"obj": obj.name, "mat": mn})

        # Connected islands + closed-shell signed volume
        visited = set()
        for f in bm.faces:
            if f.index in visited:
                continue
            comp = []
            st = [f]
            visited.add(f.index)
            while st:
                cur = st.pop()
                comp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            st.append(nf)
            faces_w = [[mw @ lp.vert.co for lp in fc.loops] for fc in comp]
            pts_w = [p for fp in faces_w for p in fp]
            mn_v = Vector((min(p.x for p in pts_w), min(p.y for p in pts_w), min(p.z for p in pts_w)))
            mx_v = Vector((max(p.x for p in pts_w), max(p.y for p in pts_w), max(p.z for p in pts_w)))
            mat_names = sorted({
                me.materials[fc.material_index].name
                for fc in comp
                if 0 <= fc.material_index < len(me.materials) and me.materials[fc.material_index]
            })
            islands_info.append({
                "obj": obj.name, "mats": mat_names, "mn": mn_v, "mx": mx_v,
                "pts": pts_w, "faces": faces_w,
            })
            if all(len(e.link_faces) == 2 for fc in comp for e in fc.edges):
                closed_shells += 1
                c = sum(pts_w, Vector((0, 0, 0))) / len(pts_w)
                vol = 0.0
                for fp in faces_w:
                    v0 = fp[0] - c
                    for k in range(1, len(fp) - 1):
                        vol += v0.dot((fp[k] - c).cross(fp[k + 1] - c)) / 6.0
                if vol < -1e-9:
                    inverted_shells += 1

        # Triangulate for SAT & full BVH
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        for f in bm.faces:
            pts = [mw @ lp.vert.co for lp in f.loops]
            cr = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            area2 = cr.length
            if area2 < 2e-7:
                continue
            n = cr / area2
            mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
            b = len(all_verts)
            all_verts.extend(pts)
            all_tris.append((b, b + 1, b + 2))
            tri_meta.append((obj.name, mn, n, n.dot(pts[0]), pts, area2 * 0.5))
            total_tris += 1
        bm.free()

    report["total_tris"] = total_tris
    report["world_bounds"] = {
        "x": [round(min(xs), 4), round(max(xs), 4)],
        "y": [round(min(ys), 4), round(max(ys), 4)],
        "z": [round(min(zs), 4), round(max(zs), 4)],
    }
    report["closed_shells"] = closed_shells
    report["inverted_shells"] = inverted_shells
    report["non_manifold_edges"] = non_manifold_edges
    report["mirrored_tex_panels_count"] = len(mirrored_tex_panels)
    report["neg_uv_visible_count"] = neg_uv_visible

    # Strict BVH Coplanar SAT at 4mm & 6mm (dot >= 0.994, exact parity with @verifier-1!)
    bvh = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True, epsilon=0.007)
    pairs = bvh.overlap(bvh)
    seen = set()
    sat4 = {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []}
    sat6 = {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []}
    for i, j in pairs:
        if i >= j or (i, j) in seen:
            continue
        seen.add((i, j))
        o1, m1, n1, d1, v1, _ = tri_meta[i]
        o2, m2, n2, d2, v2, _ = tri_meta[j]
        if n1.dot(n2) < 0.994:
            continue
        c2 = (v2[0] + v2[1] + v2[2]) / 3.0
        dist = abs(n1.dot(c2) - d1)
        if dist > 0.006:
            continue
        up = Vector((0, 0, 1)) if abs(n1.z) < 0.9 else Vector((1, 0, 0))
        ux = n1.cross(up).normalized()
        vx = n1.cross(ux).normalized()
        ov_area = tri_overlap_area_2d([(p.dot(ux), p.dot(vx)) for p in v1], [(p.dot(ux), p.dot(vx)) for p in v2])
        if ov_area < 1e-4:
            continue
        cat = "diff_mat" if m1 != m2 else ("cross_obj_same_mat" if o1 != o2 else "same_obj_same_mat")
        rec = {
            "o1": o1, "m1": m1, "o2": o2, "m2": m2,
            "dist_mm": round(dist * 1000, 2), "area_cm2": round(ov_area * 1e4, 2),
            "uvz": [round(x, 3) for x in world_to_uvz(c2)],
        }
        sat6[cat].append(rec)
        if dist <= 0.004:
            sat4[cat].append(rec)
    report["sat_4mm"] = {k: len(v) for k, v in sat4.items()}
    report["sat_6mm"] = {k: len(v) for k, v in sat6.items()}
    report["sat_6mm_samples"] = {k: v[:6] for k, v in sat6.items()}

    # Component-graph BFS floating check across ALL meshes (tol = 18 mm from Z <= 0.12 m, exact parity with @verifier-1!)
    TOL = 0.018
    n_isl = len(islands_info)
    cell = 1.2
    grid = defaultdict(list)
    for idx, isl in enumerate(islands_info):
        mn, mx = isl["mn"], isl["mx"]
        for ix in range(int(math.floor((mn.x - TOL) / cell)), int(math.floor((mx.x + TOL) / cell)) + 1):
            for iy in range(int(math.floor((mn.y - TOL) / cell)), int(math.floor((mx.y + TOL) / cell)) + 1):
                for iz in range(int(math.floor((mn.z - TOL) / cell)), int(math.floor((mx.z + TOL) / cell)) + 1):
                    grid[(ix, iy, iz)].append(idx)

    isl_bvhs = {}
    def get_bvh(idx):
        if idx not in isl_bvhs:
            vs, fs = [], []
            for fp in islands_info[idx]["faces"]:
                b = len(vs); vs.extend(fp)
                for k in range(1, len(fp) - 1):
                    fs.append((b, b + k, b + k + 1))
            isl_bvhs[idx] = BVHTree.FromPolygons(vs, fs, all_triangles=True)
        return isl_bvhs[idx]

    def aabb_le(a, b, tol):
        return (a["mn"].x <= b["mx"].x + tol and b["mn"].x <= a["mx"].x + tol and
                a["mn"].y <= b["mx"].y + tol and b["mn"].y <= a["mx"].y + tol and
                a["mn"].z <= b["mx"].z + tol and b["mn"].z <= a["mx"].z + tol)

    def isl_touch(i, j, tol):
        b1, b2 = get_bvh(i), get_bvh(j)
        if b1.overlap(b2):
            return True
        for p in islands_info[i]["pts"]:
            loc, _, _, d = b2.find_nearest(p, tol)
            if loc is not None and d <= tol:
                return True
        for p in islands_info[j]["pts"]:
            loc, _, _, d = b1.find_nearest(p, tol)
            if loc is not None and d <= tol:
                return True
        for face in islands_info[i]["faces"]:
            c = sum(face, Vector((0, 0, 0))) / len(face)
            loc, _, _, d = b2.find_nearest(c, tol)
            if loc is not None and d <= tol:
                return True
        for face in islands_info[j]["faces"]:
            c = sum(face, Vector((0, 0, 0))) / len(face)
            loc, _, _, d = b1.find_nearest(c, tol)
            if loc is not None and d <= tol:
                return True
        return False

    grounded = [False] * n_isl
    q = deque()
    for idx, isl in enumerate(islands_info):
        if isl["mn"].z <= 0.12:
            grounded[idx] = True
            q.append(idx)
    while q:
        cur = q.popleft()
        isl = islands_info[cur]
        mn, mx = isl["mn"], isl["mx"]
        cands = set()
        for ix in range(int(math.floor((mn.x - TOL) / cell)), int(math.floor((mx.x + TOL) / cell)) + 1):
            for iy in range(int(math.floor((mn.y - TOL) / cell)), int(math.floor((mx.y + TOL) / cell)) + 1):
                for iz in range(int(math.floor((mn.z - TOL) / cell)), int(math.floor((mx.z + TOL) / cell)) + 1):
                    for nb in grid[(ix, iy, iz)]:
                        if not grounded[nb]:
                            cands.add(nb)
        for nb in cands:
            if aabb_le(isl, islands_info[nb], TOL) and isl_touch(cur, nb, TOL):
                grounded[nb] = True
                q.append(nb)

    g_verts, g_tris = [], []
    for idx, isl in enumerate(islands_info):
        if not grounded[idx]:
            continue
        for fp in isl["faces"]:
            b = len(g_verts); g_verts.extend(fp)
            for k in range(1, len(fp) - 1):
                g_tris.append((b, b + k, b + k + 1))
    g_bvh = BVHTree.FromPolygons(g_verts, g_tris, all_triangles=True) if g_tris else None

    floating_list = []
    for idx, isl in enumerate(islands_info):
        if grounded[idx]:
            continue
        min_d = 999.0
        if g_bvh is not None:
            for p in isl["pts"]:
                loc, _, _, d = g_bvh.find_nearest(p)
                if loc is not None and d < min_d:
                    min_d = d
        c = (isl["mn"] + isl["mx"]) * 0.5
        floating_list.append({
            "obj": isl["obj"], "mats": isl["mats"], "dist_mm": round(min_d * 1000, 1),
            "uvz": [round(x, 3) for x in world_to_uvz(c)],
            "z_range": [round(isl["mn"].z, 3), round(isl["mx"].z, 3)],
        })
    floating_list.sort(key=lambda x: -x["dist_mm"])
    report["islands_total"] = n_isl
    report["floating_gt_18mm_count"] = len(floating_list)
    report["floating_samples"] = floating_list[:25]

    # Deep Exterior Glazing Clear Check (0.25m structural AND 0.65m furniture/art blockage across pane center + 4 inset points!)
    ng_verts, ng_tris, ng_meta = [], [], []
    for obj in mesh_objs:
        if obj.name == "FCH_Exterior_Glazing":
            continue
        me = obj.data; mw = obj.matrix_world
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:])
        for f in bm.faces:
            mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
            b = len(ng_verts)
            for l in f.loops:
                ng_verts.append(mw @ l.vert.co)
            ng_tris.append((b, b + 1, b + 2))
            ng_meta.append((obj.name, mn))
        bm.free()
    ng_bvh = BVHTree.FromPolygons(ng_verts, ng_tris, all_triangles=True)

    glaz_obj = bpy.data.objects["FCH_Exterior_Glazing"]
    mw_g = glaz_obj.matrix_world
    bm_g = bmesh.new(); bm_g.from_mesh(glaz_obj.data)
    panes_checked = 0
    blocked_struct = []
    blocked_furn = []
    for f in bm_g.faces:
        if f.calc_area() < 0.08:
            continue
        panes_checked += 1
        pts = [mw_g @ l.vert.co for l in f.loops]
        fc = sum(pts, Vector((0, 0, 0))) / len(pts)
        n = (mw_g.to_3x3() @ f.normal).normalized()
        uvz = world_to_uvz(fc)
        to_in = (uv(17.4, 7.3, fc.z) - fc).normalized()
        n_in = n if n.dot(to_in) >= 0 else -n
        sample_pts = [fc] + [fc.lerp(p, 0.65) for p in pts[:4]]
        hit_s = None
        hit_f = None
        for sp in sample_pts:
            hp, _, ip, dp = ng_bvh.ray_cast(sp + n_in * 0.02, n_in, 0.25)
            hm, _, im, dm = ng_bvh.ray_cast(sp - n_in * 0.02, -n_in, 0.25)
            if hp is not None and "Furn" not in ng_meta[ip][0] and "Trim" not in ng_meta[ip][0]:
                hit_s = {"dist": round(dp, 3), "obj": ng_meta[ip][0], "mat": ng_meta[ip][1]}
            elif hm is not None and "Furn" not in ng_meta[im][0] and "Trim" not in ng_meta[im][0]:
                hit_s = {"dist": round(dm, 3), "obj": ng_meta[im][0], "mat": ng_meta[im][1]}
            hf, _, ifu, df = ng_bvh.ray_cast(sp + n_in * 0.02, n_in, 0.65)
            if hf is not None and "Furn" in ng_meta[ifu][0]:
                if hit_f is None or df < hit_f["dist"]:
                    hit_f = {"dist": round(df, 3), "obj": ng_meta[ifu][0], "mat": ng_meta[ifu][1]}
        if hit_s:
            blocked_struct.append({"uvz": [round(x, 2) for x in uvz], **hit_s})
        if hit_f:
            blocked_furn.append({"uvz": [round(x, 2) for x in uvz], **hit_f})
    bm_g.free()
    report["exterior_panes_checked"] = panes_checked
    report["blocked_glazing_structural_count"] = len(blocked_struct)
    report["blocked_glazing_structural_samples"] = blocked_struct[:15]
    report["window_blocked_by_furniture_count"] = len(blocked_furn)
    report["window_blocked_by_furniture_samples"] = blocked_furn[:15]

    # Direct sky leaks (64 golden-spiral upward hemisphere rays x all lights)
    full_bvh = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True)
    sky_leaks = 0
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for l in lights:
        orig = l.matrix_world.translation
        for k in range(64):
            z_dir = 0.08 + 0.92 * (k + 0.5) / 64.0
            r = math.sqrt(max(0.0, 1.0 - z_dir * z_dir))
            th = golden * k
            dvec = Vector((r * math.cos(th), r * math.sin(th), z_dir)).normalized()
            if full_bvh.ray_cast(orig, dvec, 60.0)[0] is None:
                sky_leaks += 1
                break
    report["sky_leaks_count"] = sky_leaks
    return report


def setup_cycles_metal():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    sc.cycles.device = "GPU"
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.0
    sc.render.image_settings.file_format = "PNG"


def set_world(is_exterior: bool):
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new("AuditWorld")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(215.0)
    bg.inputs["Strength"].default_value = 0.16 if is_exterior else 0.10
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_temp_ground():
    bm = bmesh.new()
    me = bpy.data.meshes.new("_TempGround_Mesh")
    vs = [bm.verts.new(uv(u, v, -0.02)) for u, v in ((-40, -40), (75, -40), (75, 55), (-40, 55))]
    bm.faces.new(vs)
    bm.to_mesh(me); bm.free()
    mat = bpy.data.materials.new("_TempGround_Mat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.14, 0.22, 0.08, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(mat)
    obj = bpy.data.objects.new("_TempGround", me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def aim_cam(cam_obj, eye_uvz, tgt_uvz, lens=26.0):
    eye = uv(*eye_uvz)
    tgt = uv(*tgt_uvz)
    cam_obj.location = eye
    cam_obj.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.08
    cam_obj.data.clip_end = 500.0


def apply_cutaway_bisect(z_cut: float):
    """Non-destructive copy-style bisect ONLY on fresh in-memory scene (never saved to .blend!)."""
    for o in list(bpy.data.objects):
        if o.type != "MESH" or o.name == "_TempGround":
            continue
        if o.name in ("FCH_Roof_Dormers_RTUs",):
            o.hide_render = True
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        mw = o.matrix_world
        mwi = mw.inverted()
        p_co = mwi @ Vector((0, 0, z_cut))
        p_no = (mwi.to_3x3().transposed().inverted() @ Vector((0, 0, 1))).normalized()
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p_co, plane_no=p_no, clear_outer=True, clear_inner=False)
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()


def render_suite(audit_report: dict):
    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    setup_cycles_metal()
    add_temp_ground()

    cam_data = bpy.data.cameras.new("_AuditCam")
    cam_obj = bpy.data.objects.new("_AuditCam", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj

    shots = [
        # --- EXTERIOR HEROES & TARGETED FIX CLOSEUPS (R01-F01 & R01-F02!) ---
        ("r02_ext_01_sw_hero.png",           (14.5, -24.0, 9.5),  (19.0, 4.0, 5.2),  28.0, True,  (1280, 720), 32),
        ("r02_ext_02_se_gazebo.png",         (56.0, -17.0, 10.5), (27.5, 4.0, 5.0),  30.0, True,  (1280, 720), 32),
        ("r02_ext_03_nw_walkout_chimney.png",(-18.5, -15.5, 8.0), (10.0, 6.5, 5.0),  30.0, True,  (1280, 720), 32),
        ("r02_ext_04_ne_roof_well_byx.png",  (19.5, 36.5, 17.5),  (17.4, 9.0, 9.5),  30.0, True,  (1280, 720), 32),
        ("r02_ext_05_aerial_sw.png",         (28.0, -30.0, 26.0), (18.5, 5.5, 5.5),  28.0, True,  (1280, 720), 32),
        ("r02_ext_06_oculus_porch_flag.png", (16.5, -12.5, 6.2),  (16.8, 0.0, 5.6),  32.0, True,  (1024, 640), 32),
        ("r02_ext_07_chimney_crest_close.png",(-7.5, 6.2, 5.4),   (-0.8, 8.4, 5.0),  40.0, True,  (1024, 640), 32),
        ("r02_ext_08_flag_pediment_close.png",(25.0, -11.5, 6.6), (26.5, -2.5, 7.2), 34.0, True,  (1024, 640), 32),
        # --- INTERIOR ROOMS & TARGETED R01-F03/F04/F05 FIX CLOSEUPS ---
        ("r02_int_01_l0_banquet.png",        (9.5, 1.5, 1.85),    (2.0, 9.2, 1.45),  21.0, False, (1024, 640), 32),
        ("r02_int_02_l0_kitchen_shaker.png", (25.6, 5.8, 1.80),   (20.0, 0.8, 1.25), 21.0, False, (1024, 640), 36),
        ("r02_int_03_l0_kitchen_island.png", (18.6, 5.9, 1.75),   (24.0, 1.5, 1.15), 21.0, False, (1024, 640), 36),
        ("r02_int_04_l0_laundry_unblocked.png",(33.6, 9.2, 1.75), (32.0, 14.0, 1.15),20.0, False, (1024, 640), 32),
        ("r02_int_05_l0_lounge_elevator.png",(19.5, 14.0, 1.75),  (14.5, 6.4, 1.25), 20.0, False, (1024, 640), 32),
        ("r02_int_06_l1_living_fireplace.png",(21.0, 1.1, 4.90),  (27.8, 3.4, 4.35), 22.0, False, (1024, 640), 36),
        ("r02_int_07_l1_sleeping_dorm.png",  (9.6, 9.3, 4.95),    (2.5, 12.6, 4.45), 21.0, False, (1024, 640), 32),
        ("r02_int_08_l1_bath_unblocked.png", (11.2, 9.2, 4.95),   (15.2, 12.2, 4.40),20.0, False, (1024, 640), 36),
        ("r02_int_09_l1_study_clear_win.png",(0.95, 5.55, 4.95),  (4.65, 1.55, 4.40), 20.0, False, (1024, 640), 28),
        ("r02_int_10_l1_corridor_elevator.png",(19.5, 7.6, 4.95), (13.8, 6.4, 4.55), 20.0, False, (1024, 640), 32),
        ("r02_int_11_west_stair_headroom.png",(12.4, 5.4, 4.95),  (11.1, 2.2, 4.55), 20.0, False, (1024, 640), 32),
        ("r02_int_12_l2_lounge_reading.png", (29.8, 9.4, 8.10),   (25.2, 13.4, 7.55),20.0, False, (1024, 640), 32),
    ]

    meta_renders = []
    sc = bpy.context.scene
    for fname, eye, tgt, lens, is_ext, (rx, ry), spp in shots:
        set_world(is_ext)
        sc.render.resolution_x = rx
        sc.render.resolution_y = ry
        sc.cycles.samples = spp
        aim_cam(cam_obj, eye, tgt, lens)
        out_p = RENDER_DIR / fname
        sc.render.filepath = str(out_p)
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        dt = round(time.time() - t0, 2)
        meta_renders.append({"file": fname, "sec": dt, "res": [rx, ry], "samples": spp})
        print(f"RENDERED {fname} ({dt}s)")

    # 3 Floor-by-Floor Isometric Cutaways (fresh open per cutaway so geometry stays clean!)
    cutaways = [
        ("r02_cut_01_l0_plan.png", 2.75, (17.4, -18.5, 24.0), (17.4, 7.7, 1.2)),
        ("r02_cut_02_l1_plan.png", 5.88, (17.4, -18.5, 27.0), (17.4, 7.7, 4.4)),
        ("r02_cut_03_l2_plan.png", 9.02, (17.4, -18.5, 30.0), (17.4, 7.7, 7.5)),
    ]
    for fname, zc, eye, tgt in cutaways:
        bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
        setup_cycles_metal()
        set_world(True)
        add_temp_ground()
        apply_cutaway_bisect(zc)
        cd = bpy.data.cameras.new("_CutCam")
        co = bpy.data.objects.new("_CutCam", cd)
        bpy.context.scene.collection.objects.link(co)
        bpy.context.scene.camera = co
        sc = bpy.context.scene
        sc.render.resolution_x = 1280
        sc.render.resolution_y = 720
        sc.cycles.samples = 32
        aim_cam(co, eye, tgt, 30.0)
        out_p = RENDER_DIR / fname
        sc.render.filepath = str(out_p)
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        dt = round(time.time() - t0, 2)
        meta_renders.append({"file": fname, "sec": dt, "res": [1280, 720], "samples": 48})
        print(f"RENDERED {fname} ({dt}s)")

    metadata = {
        "asset_id": ASSET_ID,
        "revision": "revision_r02",
        "blend_sha256": audit_report["blend_sha256"],
        "blend_bytes": audit_report["blend_bytes"],
        "stale": 0,
        "renders": meta_renders,
        "audit_summary": {
            "sat_4mm": audit_report["sat_4mm"],
            "sat_6mm": audit_report["sat_6mm"],
            "inverted_shells": audit_report["inverted_shells"],
            "floating_gt_18mm_count": audit_report["floating_gt_18mm_count"],
            "blocked_glazing_structural_count": audit_report["blocked_glazing_structural_count"],
            "window_blocked_by_furniture_count": audit_report["window_blocked_by_furniture_count"],
            "sky_leaks_count": audit_report["sky_leaks_count"],
            "mirrored_tex_panels_count": audit_report["mirrored_tex_panels_count"],
            "neg_uv_visible_count": audit_report["neg_uv_visible_count"],
            "flat_2node_shaders_count": len(audit_report["flat_2node_shaders"]),
            "images_packed": f"{audit_report['images_packed']}/{audit_report['images_total']}",
            "visible_lights_count": audit_report["visible_lights_count"],
        },
    }
    (REV_DIR / "metadata.json").write_text(json.dumps(metadata, indent=2))


def main():
    REV_DIR.mkdir(parents=True, exist_ok=True)
    rep = run_verifier_parity_audit()
    (REV_DIR / "audit_report.json").write_text(json.dumps(rep, indent=2))
    print("=== R206 REVISION_R02 VERIFIER-PARITY AUDIT SUMMARY ===")
    print(json.dumps({
        "blend_sha256": rep["blend_sha256"],
        "blend_bytes": rep["blend_bytes"],
        "total_tris": rep["total_tris"],
        "closed_shells": rep["closed_shells"],
        "inverted_shells": rep["inverted_shells"],
        "non_manifold_edges": rep["non_manifold_edges"],
        "sat_4mm": rep["sat_4mm"],
        "sat_6mm": rep["sat_6mm"],
        "floating_gt_18mm_count": rep["floating_gt_18mm_count"],
        "blocked_glazing_structural_count": rep["blocked_glazing_structural_count"],
        "window_blocked_by_furniture_count": rep["window_blocked_by_furniture_count"],
        "sky_leaks_count": rep["sky_leaks_count"],
        "mirrored_tex_panels_count": rep["mirrored_tex_panels_count"],
        "neg_uv_visible_count": rep["neg_uv_visible_count"],
        "flat_2node_shaders": len(rep["flat_2node_shaders"]),
        "images_packed": f"{rep['images_packed']}/{rep['images_total']}",
        "images_external_paths": rep["images_external_paths"],
        "visible_lights_count": rep["visible_lights_count"],
        "cameras_fonts_curves_libs": [rep["cameras_count"], rep["fonts_count"], rep["curves_count"], rep["libs_count"]],
    }, indent=2))
    if rep["floating_gt_18mm_count"] > 0:
        print("FLOATING SAMPLES:", json.dumps(rep["floating_samples"][:12], indent=2))
    if rep["blocked_glazing_structural_count"] > 0:
        print("BLOCKED STRUCT GLAZING:", json.dumps(rep["blocked_glazing_structural_samples"][:10], indent=2))
    if rep["window_blocked_by_furniture_count"] > 0:
        print("BLOCKED FURN GLAZING:", json.dumps(rep["window_blocked_by_furniture_samples"][:10], indent=2))
    if sum(rep["sat_6mm"].values()) > 0:
        print("SAT 6MM SAMPLES:", json.dumps(rep["sat_6mm_samples"], indent=2))

    if os.environ.get("AUDIT_ONLY", "0") != "1":
        render_suite(rep)


if __name__ == "__main__":
    main()
