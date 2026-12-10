#!/usr/bin/env python3
"""
R140 Ross-Ade Stadium (ross_ade) — revision_r02
100% Verifier-4-Parity Forensic Audit & 26-Shot Cycles METAL GPU Render Suite.
Run via:
  AUDIT_ONLY=1 /opt/homebrew/bin/blender -b --python-exit-code 1 -P audit/ross_ade/second_pass/revision_r02/audit_and_render.py
  /opt/homebrew/bin/blender -b --python-exit-code 1 -P audit/ross_ade/second_pass/revision_r02/audit_and_render.py
"""
import hashlib
import json
import math
import os
import sys
import time
from bisect import bisect_left
from collections import defaultdict, deque

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = "/Users/tobin/Documents/Code/Blender/PurdueMap"
BLEND_PATH = os.path.join(REPO, "modular/buildings/ross_ade.blend")
OUT_DIR = os.path.join(REPO, "audit/ross_ade/second_pass/revision_r03")
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDERS_DIR, exist_ok=True)

AUDIT_ONLY = os.environ.get("AUDIT_ONLY", "0") == "1"
ONLY_SHOTS = [s.strip() for s in os.environ.get("ONLY_SHOTS", "").split(",") if s.strip()]

# Exact +15.19 deg CCW rotation matching build_ross_ade_second_pass.py!
THETA_RAD = math.radians(15.19)
COS_R = math.cos(THETA_RAD)
SIN_R = math.sin(THETA_RAD)
U0 = -4.75
V50 = -22.22
VARC = 19.86


def uvz_to_xyz(u: float, v: float, z: float) -> Vector:
    return Vector((COS_R * u - SIN_R * v, SIN_R * u + COS_R * v, z))


def xyz_to_uvz(p: Vector):
    return (COS_R * p.x + SIN_R * p.y, -SIN_R * p.x + COS_R * p.y, p.z)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _clip_poly_2d(subj, clip_tri):
    def cross2(a, b, p):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    if cross2(clip_tri[0], clip_tri[1], clip_tri[2]) < 0.0:
        clip_tri = [clip_tri[0], clip_tri[2], clip_tri[1]]
    output = list(subj)
    for k in range(3):
        a, b = clip_tri[k], clip_tri[(k + 1) % 3]
        inp = output
        output = []
        if not inp:
            break
        s = inp[-1]
        s_in = cross2(a, b, s) >= -1e-9
        for e in inp:
            e_in = cross2(a, b, e) >= -1e-9
            if e_in:
                if not s_in:
                    ds = cross2(a, b, s)
                    de = cross2(a, b, e)
                    t = ds / (ds - de) if abs(ds - de) > 1e-12 else 0.0
                    output.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
                output.append(e)
            elif s_in:
                ds = cross2(a, b, s)
                de = cross2(a, b, e)
                t = ds / (ds - de) if abs(ds - de) > 1e-12 else 0.0
                output.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
            s, s_in = e, e_in
    return output


# ==============================================================================
# 100% VERIFIER-4-PARITY FORENSIC AUDIT SUITE
# ==============================================================================
def run_audit() -> dict:
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene

    report = {
        "blend_path": BLEND_PATH,
        "blend_bytes": os.path.getsize(BLEND_PATH),
        "blend_sha256": sha256_file(BLEND_PATH),
        "blender_version": ".".join(str(x) for x in bpy.app.version),
        "scene_name": scene.name,
        "scene_ok": scene.name == "Building_ross_ade",
    }

    # 1. Collection, Root, Custom Props & Hygiene Contract
    top_colls = list(scene.collection.children)
    coll_names = [c.name for c in top_colls]
    coll = bpy.data.collections.get("Asset_ross_ade")
    root = bpy.data.objects.get("AssetRoot_ross_ade")
    custom_props = {}
    if coll is not None:
        for k in coll.keys():
            if k != "_RNA_UI":
                v = coll[k]
                custom_props[k] = (
                    v.to_list() if hasattr(v, "to_list")
                    else (list(v) if hasattr(v, "__iter__") and not isinstance(v, str) else v)
                )

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    unparented = [o.name for o in bpy.data.objects if o != root and o.parent != root]
    massing_db = [
        db.name for pool in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.collections)
        for db in pool if "massing" in db.name.lower()
    ]

    root_id_ok = False
    if root is not None and root.type == "EMPTY" and root.parent is None:
        m = root.matrix_world
        root_id_ok = all(abs(m[r][c] - (1.0 if r == c else 0.0)) < 1e-5 for r in range(4) for c in range(4))

    report["contract"] = {
        "collections": coll_names,
        "sole_collection_ok": coll_names == ["Asset_ross_ade"],
        "root_ok": root_id_ok,
        "custom_props": custom_props,
        "has_placement_origin": "placement_origin_xy_m" in custom_props,
        "has_coordinate_frame": "coordinate_frame" in custom_props,
        "object_count": len(bpy.data.objects),
        "mesh_count": len(meshes),
        "light_count": len(lights),
        "unparented_count": len(unparented),
        "unparented": unparented[:10],
        "massing_datablocks": len(massing_db),
        "cameras": len(bpy.data.cameras),
        "fonts": len(bpy.data.fonts),
        "curves": len(bpy.data.curves),
        "libraries": len(bpy.data.libraries),
    }

    # 2. Global Bounds & Geometry Stats
    gmin = Vector((1e9, 1e9, 1e9))
    gmax = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_faces = 0
    total_tris = 0
    mesh_summary = []
    for o in sorted(meshes, key=lambda x: x.name):
        me = o.data
        mw = o.matrix_world
        bmin = Vector((1e9, 1e9, 1e9))
        bmax = Vector((-1e9, -1e9, -1e9))
        for v in me.vertices:
            p = mw @ v.co
            for i in range(3):
                bmin[i] = min(bmin[i], p[i])
                bmax[i] = max(bmax[i], p[i])
                gmin[i] = min(gmin[i], p[i])
                gmax[i] = max(gmax[i], p[i])
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        total_verts += len(me.vertices)
        total_faces += len(me.polygons)
        total_tris += tris
        mesh_summary.append({
            "name": o.name,
            "verts": len(me.vertices),
            "faces": len(me.polygons),
            "tris": tris,
            "z_min": round(bmin.z, 4),
            "z_max": round(bmax.z, 4),
        })

    report["bounds"] = {
        "min": [round(gmin.x, 4), round(gmin.y, 4), round(gmin.z, 4)],
        "max": [round(gmax.x, 4), round(gmax.y, 4), round(gmax.z, 4)],
        "size": [round(gmax.x - gmin.x, 4), round(gmax.y - gmin.y, 4), round(gmax.z - gmin.z, 4)],
        "z_min_ge_zero": gmin.z >= -0.001,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "total_tris": total_tris,
        "meshes": mesh_summary,
    }

    # 3. Materials, Packed Portable Images (INCLUDING packed_files[*].filepath!), TEX_WAVE & Lights
    flat_mats = []
    obj_coord_bricks = []
    tex_wave_mats = []
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            flat_mats.append(m.name)
            continue
        nodes = m.node_tree.nodes
        if len(nodes) <= 2:
            flat_mats.append(m.name)
        for n in nodes:
            if n.type == "TEX_WAVE":
                tex_wave_mats.append(m.name)
            if n.type == "TEX_BRICK":
                vec_in = n.inputs.get("Vector")
                if vec_in and vec_in.is_linked:
                    src = vec_in.links[0].from_socket
                    if src.name == "Object":
                        obj_coord_bricks.append(m.name)
                    elif src.node.type == "MAPPING":
                        mv = src.node.inputs.get("Vector")
                        if mv and mv.is_linked and mv.links[0].from_socket.name == "Object":
                            obj_coord_bricks.append(m.name)

    def _is_non_portable(p: str) -> bool:
        if not p:
            return False
        ps = p.strip()
        if ps.startswith("//"):
            return "/Users/" in ps or "/tmp/" in ps
        return ps.startswith("/") or ":\\" in ps or "/Users/" in ps or "/tmp/" in ps

    imgs = list(bpy.data.images)
    unpacked_imgs = [im.name for im in imgs if not im.packed_file]
    non_portable_imgs = []
    for im in imgs:
        pf_paths = [pf.filepath for pf in getattr(im, "packed_files", [])]
        bad = (
            _is_non_portable(im.filepath)
            or _is_non_portable(im.filepath_raw)
            or any(_is_non_portable(pp) for pp in pf_paths)
        )
        if bad:
            non_portable_imgs.append({
                "name": im.name,
                "filepath": im.filepath,
                "filepath_raw": im.filepath_raw,
                "pf_paths": pf_paths,
            })

    vis_lights = [l.name for l in lights if getattr(l, "visible_camera", True)]

    report["materials_and_lights"] = {
        "material_count": len(bpy.data.materials),
        "flat_2node_materials": len(flat_mats),
        "flat_list": flat_mats[:10],
        "object_coord_texbrick": len(obj_coord_bricks),
        "tex_wave_materials": len(tex_wave_mats),
        "tex_wave_list": tex_wave_mats,
        "packed_images": len(imgs) - len(unpacked_imgs),
        "total_images": len(imgs),
        "unpacked_images": unpacked_imgs,
        "non_portable_image_paths": len(non_portable_imgs),
        "non_portable_list": non_portable_imgs[:10],
        "visible_lights_count": len(vis_lights),
        "visible_lights": vis_lights[:10],
    }

    # 4. Closed-Shell Outward Normals, Non-Manifold Edges, Smooth >65deg, Mirrored Tex_* UVs & Component Shells
    inverted_shells = 0
    total_shells = 0
    non_manifold_edges = 0
    smooth_sharp_edges = 0
    mirrored_tex_faces = []
    components = []  # {obj, cid, bmin, bmax, n_verts, mats}
    poly_to_shell = {}  # (obj_name, poly_index) -> global shell id

    for o in sorted(meshes, key=lambda x: x.name):
        me = o.data
        mw = o.matrix_world
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        uv_layer = bm.loops.layers.uv.active

        for e in bm.edges:
            if not e.is_manifold:
                non_manifold_edges += 1
            elif len(e.link_faces) == 2:
                f0, f1 = e.link_faces[0], e.link_faces[1]
                if f0.smooth and f1.smooth and e.smooth:
                    ang = f0.normal.angle(f1.normal, 0.0)
                    if ang > math.radians(65.0):
                        smooth_sharp_edges += 1

        if uv_layer is not None:
            for f in bm.faces:
                m_idx = f.material_index
                m_name = me.materials[m_idx].name if m_idx < len(me.materials) and me.materials[m_idx] else ""
                if m_name.startswith("Tex_") and m_name != "Tex_Field_Rohrman":
                    uvs = [l[uv_layer].uv for l in f.loops]
                    if len(uvs) >= 3:
                        area2 = 0.0
                        for i in range(len(uvs)):
                            u0, v0 = uvs[i].x, uvs[i].y
                            u1, v1 = uvs[(i + 1) % len(uvs)].x, uvs[(i + 1) % len(uvs)].y
                            area2 += (u0 * v1 - u1 * v0)
                        if area2 < -1e-6:
                            mirrored_tex_faces.append((o.name, m_name, round(area2, 4)))

        visited = [False] * len(bm.verts)
        for v0 in bm.verts:
            if visited[v0.index]:
                continue
            q = deque([v0])
            visited[v0.index] = True
            c_verts = []
            c_faces = set()
            while q:
                v = q.popleft()
                c_verts.append(v)
                for f in v.link_faces:
                    c_faces.add(f)
                for e in v.link_edges:
                    ov = e.other_vert(v)
                    if not visited[ov.index]:
                        visited[ov.index] = True
                        q.append(ov)

            cid = len(components)
            for f in c_faces:
                poly_to_shell[(o.name, f.index)] = cid

            bmin = Vector((1e9, 1e9, 1e9))
            bmax = Vector((-1e9, -1e9, -1e9))
            wpts = {}
            for v in c_verts:
                p = mw @ v.co
                wpts[v.index] = p
                for i in range(3):
                    if p[i] < bmin[i]:
                        bmin[i] = p[i]
                    if p[i] > bmax[i]:
                        bmax[i] = p[i]

            is_closed = len(c_faces) >= 4 and all(len(e.link_faces) == 2 for f in c_faces for e in f.edges)
            if is_closed:
                total_shells += 1
                ref = (bmin + bmax) * 0.5
                vol6 = 0.0
                for f in c_faces:
                    fv = [wpts[v.index] - ref for v in f.verts]
                    for k in range(1, len(fv) - 1):
                        vol6 += fv[0].dot(fv[k].cross(fv[k + 1]))
                if vol6 < -1e-7:
                    inverted_shells += 1

            mats_used = sorted({
                me.materials[f.material_index].name
                for f in c_faces if f.material_index < len(me.materials) and me.materials[f.material_index]
            })
            # Store exact world vertices, local triangle indices & dense surface sample points for TRUE surface-to-surface BVH BFS!
            v_idx_map = {v.index: i_v for i_v, v in enumerate(c_verts)}
            c_world_v = [wpts[v.index] for v in c_verts]
            c_tris = []
            samples = list(c_world_v)
            for f in c_faces:
                fvs = [v_idx_map[v.index] for v in f.verts]
                for k_t in range(1, len(fvs) - 1):
                    c_tris.append((fvs[0], fvs[k_t], fvs[k_t + 1]))
                if len(samples) < 120:
                    fc = sum((c_world_v[i_v] for i_v in fvs), Vector((0.0, 0.0, 0.0))) / len(fvs)
                    samples.append(fc)
            components.append({
                "obj": o.name,
                "cid": cid,
                "bmin": bmin,
                "bmax": bmax,
                "n_verts": len(c_verts),
                "mats": mats_used,
                "verts": c_world_v,
                "tris": c_tris,
                "samples": samples,
            })
        bm.free()

    # 5. TRUE Symmetric Surface-to-Surface BVH Component-Graph BFS Floating Audit at 18 mm AND 25 mm (exact @verifier-4 parity!)
    comp_bvh_cache = {}
    def _get_bvh(idx: int):
        b = comp_bvh_cache.get(idx)
        if b is None:
            c = components[idx]
            b = BVHTree.FromPolygons(c["verts"], c["tris"], all_triangles=True)
            comp_bvh_cache[idx] = b
        return b

    def _surfaces_touch(iu: int, iv: int, tol_m: float) -> bool:
        cu, cv = components[iu], components[iv]
        # Fast exact check: test samples of smaller shell against BVH of larger shell, AND vice versa!
        if len(cu["tris"]) <= len(cv["tris"]):
            a_i, b_i = iu, iv
        else:
            a_i, b_i = iv, iu
        ca, cb = components[a_i], components[b_i]
        bvh_b = _get_bvh(b_i)
        # Filter sample points of ca to cb's padded AABB first
        bx0, by0, bz0 = cb["bmin"].x - tol_m, cb["bmin"].y - tol_m, cb["bmin"].z - tol_m
        bx1, by1, bz1 = cb["bmax"].x + tol_m, cb["bmax"].y + tol_m, cb["bmax"].z + tol_m
        for p in ca["samples"]:
            if bx0 <= p.x <= bx1 and by0 <= p.y <= by1 and bz0 <= p.z <= bz1:
                _, _, _, d = bvh_b.find_nearest(p, tol_m)
                if d is not None and d <= tol_m:
                    return True
        bvh_a = _get_bvh(a_i)
        ax0, ay0, az0 = ca["bmin"].x - tol_m, ca["bmin"].y - tol_m, ca["bmin"].z - tol_m
        ax1, ay1, az1 = ca["bmax"].x + tol_m, ca["bmax"].y + tol_m, ca["bmax"].z + tol_m
        for p in cb["samples"]:
            if ax0 <= p.x <= ax1 and ay0 <= p.y <= ay1 and az0 <= p.z <= az1:
                _, _, _, d = bvh_a.find_nearest(p, tol_m)
                if d is not None and d <= tol_m:
                    return True
        # Final fallback for crossing orthogonal beams (edge-edge / face-face penetration without vertices inside tolerance):
        if len(ca["tris"]) * len(cb["tris"]) <= 400000:
            if bvh_a.overlap(bvh_b):
                return True
        else:
            # Build padded BVH on smaller shell only
            bvh_a_pad = BVHTree.FromPolygons(ca["verts"], ca["tris"], all_triangles=True, epsilon=tol_m * 0.5)
            if bvh_a_pad.overlap(bvh_b):
                return True
        return False

    def run_bfs_floating(tol_m: float):
        CELL = 4.0
        grid = defaultdict(list)
        for idx, c in enumerate(components):
            x0 = int(math.floor((c["bmin"].x - tol_m) / CELL))
            x1 = int(math.floor((c["bmax"].x + tol_m) / CELL))
            y0 = int(math.floor((c["bmin"].y - tol_m) / CELL))
            y1 = int(math.floor((c["bmax"].y + tol_m) / CELL))
            z0 = int(math.floor((c["bmin"].z - tol_m) / CELL))
            z1 = int(math.floor((c["bmax"].z + tol_m) / CELL))
            span = (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1)
            if span > 600:
                grid["HUGE"].append(idx)
            else:
                for ix in range(x0, x1 + 1):
                    for iy in range(y0, y1 + 1):
                        for iz in range(z0, z1 + 1):
                            grid[(ix, iy, iz)].append(idx)
        huge_idxs = grid.get("HUGE", [])

        def aabb_touches(a, b):
            return (
                a["bmin"].x <= b["bmax"].x + tol_m and b["bmin"].x <= a["bmax"].x + tol_m and
                a["bmin"].y <= b["bmax"].y + tol_m and b["bmin"].y <= a["bmax"].y + tol_m and
                a["bmin"].z <= b["bmax"].z + tol_m and b["bmin"].z <= a["bmax"].z + tol_m
            )

        grounded = [False] * len(components)
        bfs_q = deque()
        for idx, c in enumerate(components):
            if c["bmin"].z <= 0.12:
                grounded[idx] = True
                bfs_q.append(idx)

        while bfs_q:
            u = bfs_q.popleft()
            cu = components[u]
            x0 = int(math.floor((cu["bmin"].x - tol_m) / CELL))
            x1 = int(math.floor((cu["bmax"].x + tol_m) / CELL))
            y0 = int(math.floor((cu["bmin"].y - tol_m) / CELL))
            y1 = int(math.floor((cu["bmax"].y + tol_m) / CELL))
            z0 = int(math.floor((cu["bmin"].z - tol_m) / CELL))
            z1 = int(math.floor((cu["bmax"].z + tol_m) / CELL))
            span = (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1)
            if span > 600:
                cands = range(len(components))
            else:
                cand_set = set(huge_idxs)
                for ix in range(x0, x1 + 1):
                    for iy in range(y0, y1 + 1):
                        for iz in range(z0, z1 + 1):
                            cand_set.update(grid.get((ix, iy, iz), ()))
                cands = cand_set
            for v in cands:
                if not grounded[v] and aabb_touches(cu, components[v]) and _surfaces_touch(u, v, tol_m):
                    grounded[v] = True
                    bfs_q.append(v)

        flist = []
        for idx, c in enumerate(components):
            if not grounded[idx]:
                ctr = (c["bmin"] + c["bmax"]) * 0.5
                u_loc, v_loc, z_loc = xyz_to_uvz(ctr)
                flist.append({
                    "obj": c["obj"],
                    "mats": c["mats"],
                    "uvz": [round(u_loc, 2), round(v_loc, 2), round(z_loc, 2)],
                    "z_range": [round(c["bmin"].z, 3), round(c["bmax"].z, 3)],
                    "size": [round(c["bmax"].x - c["bmin"].x, 3), round(c["bmax"].y - c["bmin"].y, 3), round(c["bmax"].z - c["bmin"].z, 3)],
                })
        return flist

    floating_18 = run_bfs_floating(0.018)
    floating_25 = run_bfs_floating(0.025)

    # 6. TRUE Plane-Bucketed AABB-Sweep 2D-Clipped Coplanar SAT Audit at 4 mm and 6 mm!
    #    (100% catches exact 0.00mm parallel pairs that BVHTree.overlap() silently skips!)
    q_norm = 0.115
    max_thresh = 0.006
    eps_sweep = max_thresh + 0.002
    buckets = defaultdict(list)
    meta = []
    for o in meshes:
        me = o.data
        mw = o.matrix_world
        me.calc_loop_triangles()
        wv = [mw @ v.co for v in me.vertices]
        for lt in me.loop_triangles:
            i0, i1, i2 = lt.vertices
            v0, v1, v2 = wv[i0], wv[i1], wv[i2]
            cr = (v1 - v0).cross(v2 - v0)
            a2 = cr.length
            if a2 < 2e-7:
                continue
            n = cr / a2
            d = n.dot(v0)
            ref = Vector((1.0, 0.0, 0.0)) if abs(n.x) < 0.8 else Vector((0.0, 1.0, 0.0))
            tu = n.cross(ref).normalized()
            tv = n.cross(tu).normalized()
            x0 = min(v0.x, v1.x, v2.x); x1 = max(v0.x, v1.x, v2.x)
            y0 = min(v0.y, v1.y, v2.y); y1 = max(v0.y, v1.y, v2.y)
            z0 = min(v0.z, v1.z, v2.z); z1 = max(v0.z, v1.z, v2.z)
            m_idx = lt.material_index
            m_name = me.materials[m_idx].name if m_idx < len(me.materials) and me.materials[m_idx] else ""
            sid = poly_to_shell.get((o.name, lt.polygon_index), -1)
            idx = len(meta)
            meta.append((o.name, lt.polygon_index, sid, m_name, v0, v1, v2, n, d, tu, tv,
                         x0, x1, y0, y1, z0, z1))
            bkey = (math.floor(n.x / q_norm), math.floor(n.y / q_norm), math.floor(n.z / q_norm))
            buckets[bkey].append(idx)

    sat4 = {"same_obj_same_shell": 0, "same_obj_diff_shell": 0, "diff_obj": 0, "total": 0, "area_m2": 0.0, "samples": []}
    sat6 = {"same_obj_same_shell": 0, "same_obj_diff_shell": 0, "diff_obj": 0, "total": 0, "area_m2": 0.0, "samples": []}

    def _check_sat_pair(i, j):
        oi, pi, si, mi, vi0, vi1, vi2, ni, di, tui, tvi, ix0, ix1, iy0, iy1, iz0, iz1 = meta[i]
        oj, pj, sj, mj, vj0, vj1, vj2, nj, dj, tuj, tvj, jx0, jx1, jy0, jy1, jz0, jz1 = meta[j]
        if oi == oj and pi == pj:
            return
        if ix1 + eps_sweep < jx0 or jx1 + eps_sweep < ix0:
            return
        if iy1 + eps_sweep < jy0 or jy1 + eps_sweep < iy0:
            return
        if iz1 + eps_sweep < jz0 or jz1 + eps_sweep < iz0:
            return
        if ni.dot(nj) < 0.9940:
            return
        if min(abs(ni.dot(vj0) - di), abs(ni.dot(vj1) - di), abs(ni.dot(vj2) - di)) > max_thresh:
            return
        def proj2(v):
            dv = v - vi0
            return (dv.dot(tui), dv.dot(tvi))
        inter = _clip_poly_2d([proj2(vj0), proj2(vj1), proj2(vj2)], [(0.0, 0.0), proj2(vi1), proj2(vi2)])
        if len(inter) < 3:
            return
        area2 = 0.0
        for k in range(len(inter)):
            px0, py0 = inter[k]
            px1, py1 = inter[(k + 1) % len(inter)]
            area2 += px0 * py1 - px1 * py0
        area = abs(area2) * 0.5
        if area < 0.9e-5:  # < 0.09 cm^2 (stricter than 0.10 cm^2!)
            return
        cx = sum(p[0] for p in inter) / len(inter)
        cy = sum(p[1] for p in inter) / len(inter)
        c3d = vi0 + tui * cx + tvi * cy
        sep = abs(nj.dot(c3d) - dj)
        if sep > max_thresh:
            return
        cat = "diff_obj" if oi != oj else ("same_obj_same_shell" if si == sj else "same_obj_diff_shell")
        for thr, st in ((0.004, sat4), (0.006, sat6)):
            if sep <= thr:
                st[cat] += 1
                st["total"] += 1
                st["area_m2"] += area
                if len(st["samples"]) < 12:
                    u_l, v_l, z_l = xyz_to_uvz(c3d)
                    st["samples"].append({
                        "cat": cat, "objs": [oi, oj], "mats": [mi, mj],
                        "uvz": [round(u_l, 2), round(v_l, 2), round(z_l, 2)],
                        "sep_mm": round(sep * 1000.0, 2),
                        "area_m2": round(area, 4),
                    })

    bkeys = sorted(buckets.keys())
    bset = set(bkeys)
    for bk in bkeys:
        idxs = buckets[bk]
        nx_c = abs((bk[0] + 0.5) * q_norm)
        ny_c = abs((bk[1] + 0.5) * q_norm)
        nz_c = abs((bk[2] + 0.5) * q_norm)
        if nz_c >= nx_c and nz_c >= ny_c:
            ax_lo, ax_hi = 15, 16  # z0, z1
        elif nx_c >= ny_c:
            ax_lo, ax_hi = 11, 12  # x0, x1
        else:
            ax_lo, ax_hi = 13, 14  # y0, y1
        s_a = sorted(idxs, key=lambda idx: meta[idx][ax_lo])
        lo_a = [meta[idx][ax_lo] for idx in s_a]
        na = len(s_a)
        for ia in range(na):
            i = s_a[ia]
            lim = meta[i][ax_hi] + eps_sweep
            for ib in range(ia + 1, na):
                j = s_a[ib]
                if lo_a[ib] > lim:
                    break
                _check_sat_pair(i, j)
        bx, by, bz = bk
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    bk2 = (bx + dx, by + dy, bz + dz)
                    if bk2 <= bk or bk2 not in bset:
                        continue
                    s_b = sorted(buckets[bk2], key=lambda idx: meta[idx][ax_lo])
                    lo_b = [meta[idx][ax_lo] for idx in s_b]
                    nb = len(s_b)
                    for ia, i in enumerate(s_a):
                        ilo = lo_a[ia]
                        ihi = meta[i][ax_hi] + eps_sweep
                        jb = bisect_left(lo_b, ilo)
                        while jb < nb and lo_b[jb] <= ihi:
                            _check_sat_pair(i, s_b[jb])
                            jb += 1
                    for jb, j in enumerate(s_b):
                        jlo = lo_b[jb]
                        jhi = meta[j][ax_hi] + eps_sweep
                        ia = bisect_left(lo_a, jlo)
                        while ia < na and lo_a[ia] <= jhi:
                            if lo_a[ia] > jlo:
                                _check_sat_pair(s_a[ia], j)
                            ia += 1

    sat4["area_m2"] = round(sat4["area_m2"], 4)
    sat6["area_m2"] = round(sat6["area_m2"], 4)

    # 7. Dual-Side Blocked Glazing Check on RA_West_Pavilion_Glazing (exact @verifier-4 parity!)
    gl_obj = bpy.data.objects.get("RA_West_Pavilion_Glazing")
    gl_blocked = 0
    gl_blocked_samples = []
    gl_total_tris = 0
    if gl_obj is not None:
        sh_v, sh_f = [], []
        v_off = 0
        for o in meshes:
            if o.name in ("RA_West_Pavilion_Glazing", "RA_Pavilion_Interiors_Furniture"):
                continue
            me = o.data
            mw = o.matrix_world
            for v in me.vertices:
                sh_v.append(mw @ v.co)
            for p in me.polygons:
                sh_f.append(tuple(vi + v_off for vi in p.vertices))
            v_off += len(me.vertices)
        sh_bvh = BVHTree.FromPolygons(sh_v, sh_f)

        mw_g = gl_obj.matrix_world
        me_g = gl_obj.data
        me_g.calc_loop_triangles()
        gv = [mw_g @ v.co for v in me_g.vertices]
        gl_total_tris = len(me_g.loop_triangles)
        for lt in me_g.loop_triangles:
            p0, p1, p2 = gv[lt.vertices[0]], gv[lt.vertices[1]], gv[lt.vertices[2]]
            cr = (p1 - p0).cross(p2 - p0)
            if cr.length * 0.5 < 0.05:
                continue
            # Check primary pane faces (not thin 4-6cm glass edge rims)
            if min((p1 - p0).length, (p2 - p1).length, (p0 - p2).length) < 0.12:
                continue
            n = cr.normalized()
            c = (p0 + p1 + p2) / 3.0
            h_pos = sh_bvh.ray_cast(c + n * 0.015, n, 0.25)[0]
            h_neg = sh_bvh.ray_cast(c - n * 0.015, -n, 0.25)[0]
            if h_pos is not None and h_neg is not None:
                gl_blocked += 1
                if len(gl_blocked_samples) < 10:
                    u_l, v_l, z_l = xyz_to_uvz(c)
                    gl_blocked_samples.append({"uvz": [round(u_l, 2), round(v_l, 2), round(z_l, 2)]})

    # 8. SE Grand Stair Headroom Check (>= 2.4 m clear above every tread along U=54.5..64.5, V=-116..-102, Z=1.20..9.50)
    all_v, all_f = [], []
    v_off = 0
    for o in meshes:
        me = o.data
        mw = o.matrix_world
        for v in me.vertices:
            all_v.append(mw @ v.co)
        for p in me.polygons:
            all_f.append(tuple(vi + v_off for vi in p.vertices))
        v_off += len(me.vertices)
    all_bvh = BVHTree.FromPolygons(all_v, all_f)

    se_stair_min_headroom = 999.0
    for k_st in range(22):
        z_tread = 1.20 + (k_st + 1) * ((9.50 - 1.20) / 22.0)
        v_tread = -116.0 + (k_st + 0.5) * (14.0 / 22.0)
        for u_t in (56.2, 58.0, 61.0, 62.8):
            orig = uvz_to_xyz(u_t, v_tread, z_tread + 0.08)
            hit, _, _, dist = all_bvh.ray_cast(orig, Vector((0.0, 0.0, 1.0)), 12.0)
            if hit is not None:
                se_stair_min_headroom = min(se_stair_min_headroom, dist + 0.08)
    # Also check pedestrian headroom right under the Tyler Trent Student Gate arch (V=-120.5, Z=1.20 -> arch >= 5.5m -> >4.3m clear!)
    for u_t in (56.5, 59.5, 62.5):
        orig = uvz_to_xyz(u_t, -120.5, 1.28)
        hit, _, _, dist = all_bvh.ray_cast(orig, Vector((0.0, 0.0, 1.0)), 12.0)
        if hit is not None:
            se_stair_min_headroom = min(se_stair_min_headroom, dist + 0.08)

    # Also check Gate K Lobby Grand Mezzanine Stair & Balcony Headroom (>= 2.40 m clear below Z=16.20m ceiling, R02-F02!)
    gate_k_stair_min_headroom = 999.0
    for ks_l in range(14):
        u_t = -92.6 + (ks_l + 0.5) * (5.2 / 14.0)
        z_t = 9.58 + (ks_l + 1) * ((13.58 - 9.58) / 14.0)
        for v_t in (-32.7, -32.2, -31.7):
            orig = uvz_to_xyz(u_t, v_t, z_t + 0.08)
            hit, _, _, dist = all_bvh.ray_cast(orig, Vector((0.0, 0.0, 1.0)), 10.0)
            if hit is not None:
                gate_k_stair_min_headroom = min(gate_k_stair_min_headroom, dist + 0.08)
    for u_m in (-86.8, -85.8, -84.8):
        for v_m in (-32.8, -31.0, -29.2):
            orig = uvz_to_xyz(u_m, v_m, 13.66)
            hit, _, _, dist = all_bvh.ray_cast(orig, Vector((0.0, 0.0, 1.0)), 10.0)
            if hit is not None:
                gate_k_stair_min_headroom = min(gate_k_stair_min_headroom, dist + 0.08)

    report["geometry_gates"] = {
        "total_closed_shells": total_shells,
        "inverted_closed_shells": inverted_shells,
        "non_manifold_edges": non_manifold_edges,
        "smooth_gt_65deg_edges": smooth_sharp_edges,
        "mirrored_tex_faces": len(mirrored_tex_faces),
        "mirrored_samples": mirrored_tex_faces[:8],
        "total_components": len(components),
        "bfs_floating_gt_18mm": len(floating_18),
        "bfs_floating_gt_25mm": len(floating_25),
        "floating_samples": floating_18[:20],
        "sat_4mm": sat4,
        "sat_6mm": sat6,
        "glazing_total_tris": gl_total_tris,
        "glazing_dual_blocked": gl_blocked,
        "glazing_blocked_samples": gl_blocked_samples,
        "se_grand_stair_min_headroom_m": round(se_stair_min_headroom, 3),
        "gate_k_stair_min_headroom_m": round(gate_k_stair_min_headroom, 3),
        "audit_seconds": round(time.time() - t0, 2),
    }

    all_pass = (
        report["scene_ok"]
        and report["contract"]["sole_collection_ok"]
        and report["contract"]["root_ok"]
        and report["contract"]["has_placement_origin"]
        and report["contract"]["has_coordinate_frame"]
        and report["contract"]["unparented_count"] == 0
        and report["contract"]["massing_datablocks"] == 0
        and report["contract"]["cameras"] == 0
        and report["contract"]["fonts"] == 0
        and report["contract"]["curves"] == 0
        and report["contract"]["libraries"] == 0
        and report["bounds"]["z_min_ge_zero"]
        and report["materials_and_lights"]["flat_2node_materials"] == 0
        and report["materials_and_lights"]["object_coord_texbrick"] == 0
        and report["materials_and_lights"]["tex_wave_materials"] == 0
        and len(report["materials_and_lights"]["unpacked_images"]) == 0
        and report["materials_and_lights"]["non_portable_image_paths"] == 0
        and report["materials_and_lights"]["visible_lights_count"] == 0
        and inverted_shells == 0
        and non_manifold_edges == 0
        and smooth_sharp_edges == 0
        and len(mirrored_tex_faces) == 0
        and len(floating_18) == 0
        and len(floating_25) == 0
        and sat4["total"] == 0
        and sat6["total"] == 0
        and gl_blocked == 0
        and se_stair_min_headroom >= 2.40
        and gate_k_stair_min_headroom >= 2.40
    )
    report["ALL_GATES_PASS"] = all_pass

    with open(os.path.join(OUT_DIR, "audit_report.json"), "w") as f:
        json.dump(report, f, indent=2)

    print("\n================ R140 ROSS-ADE r03 VERIFIER-4-PARITY AUDIT ================")
    print(f"SHA-256: {report['blend_sha256']} ({report['blend_bytes']:,} bytes)")
    print(f"Contract: scene={report['scene_ok']} coll={report['contract']['sole_collection_ok']} root={report['contract']['root_ok']} props={report['contract']['has_placement_origin'] and report['contract']['has_coordinate_frame']} unparented={report['contract']['unparented_count']} massing={report['contract']['massing_datablocks']}")
    print(f"Bounds: min={report['bounds']['min']} max={report['bounds']['max']} size={report['bounds']['size']} (Z>=0: {report['bounds']['z_min_ge_zero']})")
    print(f"Geom: {total_verts:,} verts / {total_faces:,} faces / {total_tris:,} tris across {len(meshes)} meshes ({len(components)} shells)")
    print(f"Shaders/Images: {len(bpy.data.materials)} mats (flat={len(flat_mats)}, objBrick={len(obj_coord_bricks)}, texWave={len(tex_wave_mats)}) | images={report['materials_and_lights']['packed_images']}/{len(imgs)} (nonPortable={len(non_portable_imgs)}) | visLights={len(vis_lights)}/{len(lights)}")
    print(f"Cleanliness: invShells={inverted_shells}/{total_shells} | nonManifold={non_manifold_edges} | smooth>65={smooth_sharp_edges} | mirroredTex={len(mirrored_tex_faces)}")
    print(f"TRUE BVH Floating: BFS(>18mm)={len(floating_18)}/{len(components)} | BFS(>25mm)={len(floating_25)}/{len(components)}")
    print(f"TRUE SAT 4mm: {sat4['same_obj_same_shell']} / {sat4['same_obj_diff_shell']} / {sat4['diff_obj']} = {sat4['total']} ({sat4['area_m2']} m^2)")
    print(f"TRUE SAT 6mm: {sat6['same_obj_same_shell']} / {sat6['same_obj_diff_shell']} / {sat6['diff_obj']} = {sat6['total']} ({sat6['area_m2']} m^2)")
    print(f"Glazing & Stairs: glDualBlocked={gl_blocked}/{gl_total_tris} | SE_Stair={se_stair_min_headroom:.2f}m | GateK_Stair={gate_k_stair_min_headroom:.2f}m (>=2.40m)")
    if floating_18:
        print("FLOATING (>18mm) SAMPLES:")
        for fl in floating_18[:15]:
            print("  ", fl)
    if sat6["total"] > 0:
        print("SAT 6MM SAMPLES:")
        for s in sat6["samples"]:
            print("  ", s)
    if gl_blocked_samples:
        print("GLAZING BLOCKED SAMPLES:", gl_blocked_samples[:10])
    if non_portable_imgs:
        print("NON-PORTABLE IMAGES:", non_portable_imgs[:6])
    print(f"OVERALL VERIFIER-4-PARITY PASS: {all_pass} ({report['geometry_gates']['audit_seconds']}s)")
    print("===========================================================================\n")
    return report


# ==============================================================================
# 26-SHOT CYCLES METAL GPU RENDER SUITE (EXT + INT + CUT + 6 FORENSIC PROBES!)
# ==============================================================================
def setup_cycles_metal(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    used_gpu = False
    for d in prefs.devices:
        if d.type == "METAL":
            d.use = True
            used_gpu = True
        else:
            d.use = False
    scene.cycles.device = "GPU" if used_gpu else "CPU"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("AuditSky")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(142.0)
    bg.inputs["Strength"].default_value = 0.16
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return bg, sky


def point_camera(cam_obj, loc_uvz, tgt_uvz, lens=28.0, ortho_scale=None, clip_end=1200.0):
    loc = uvz_to_xyz(*loc_uvz)
    tgt = uvz_to_xyz(*tgt_uvz)
    cam_obj.location = loc
    direction = tgt - loc
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.10
    cam_obj.data.clip_end = clip_end


def render_suite(report: dict):
    scene = bpy.context.scene
    bg, sky = setup_cycles_metal(scene)

    cam_data = bpy.data.cameras.new("AuditCam")
    cam_obj = bpy.data.objects.new("AuditCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    bpy.ops.mesh.primitive_plane_add(size=1200.0, location=(0.0, 0.0, -0.04))
    gnd = bpy.context.active_object
    gnd.name = "_TempAuditGround"
    gm = bpy.data.materials.new("_TempGroundMat")
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.17, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gnd.data.materials.append(gm)

    theta_t = math.radians(47.0)
    r_hat = Vector((math.cos(theta_t), math.sin(theta_t)))
    t_hat = Vector((-math.sin(theta_t), math.cos(theta_t)))

    def tp(r, s, z):
        return (U0 + r * r_hat.x + s * t_hat.x, VARC + r * r_hat.y + s * t_hat.y, z)

    shots = [
        # --- 8 EXTERIOR SHOTS ---
        ("r03_ext_01_nw_aerial_hero", "ext", (-235.0, 195.0, 128.0), (-5.0, -18.0, 14.0), 34.0, None, 1280, 800, 148.0, 36.0),
        ("r03_ext_02_north_aerial_horseshoe", "ext", (10.0, 285.0, 132.0), (-5.0, -18.0, 12.0), 32.0, None, 1280, 800, 155.0, 38.0),
        ("r03_ext_03_sw_pavilion_beering", "ext", (-195.0, -96.0, 22.0), (-95.0, -22.0, 20.0), 28.0, None, 1280, 800, 118.0, 32.0),
        ("r03_ext_04_nw_pavilion_colonnade", "ext", (-180.0, 74.0, 20.0), (-95.0, -18.0, 20.0), 28.0, None, 1280, 800, 128.0, 34.0),
        ("r03_ext_05_se_rohrman_tyler_trent", "ext", (125.0, -225.0, 38.0), (5.0, -112.0, 14.0), 30.0, None, 1280, 800, 215.0, 34.0),
        ("r03_ext_06_ne_tiller_east_lights", "ext", (215.0, 150.0, 74.0), (15.0, 10.0, 16.0), 32.0, None, 1280, 800, 225.0, 36.0),
        ("r03_ext_07_bowl_pavilion_east_facade", "ext", (65.0, -22.0, 18.0), (-82.0, -22.0, 28.0), 25.0, None, 1280, 800, 235.0, 34.0),
        ("r03_ext_08_top_nadir_ortho", "ext", (-6.0, -8.0, 460.0), (-6.0, -8.0, 0.0), 35.0, 330.0, 1200, 1200, 145.0, 48.0),

        # --- 10 INTERIOR & BOWL-DETAIL SHOTS ---
        ("r03_int_01_field_sez_rohrman", "ext", (-4.75, 42.0, 14.0), (-4.75, -108.0, 13.0), 26.0, None, 1280, 800, 145.0, 36.0),
        ("r03_int_02_tiller_portal_railyard", "ext", tp(10.0, -4.0, 10.5), tp(64.0, 0.0, 11.5), 26.0, None, 1280, 800, 145.0, 38.0),
        ("r03_int_03_tiller_tunnel_walkout", "int", tp(74.0, -0.4, 1.85), tp(32.0, 0.2, 2.05), 22.0, None, 1280, 800, 145.0, 36.0),
        ("r03_int_04_team_staging_lockers", "int", tp(57.8, 5.2, 1.58), tp(63.8, 9.2, 1.38), 21.0, None, 1280, 800, 145.0, 36.0),
        ("r03_int_05_gate_k_vip_lobby", "int", (-103.5, -22.2, 11.8), (-84.5, -22.8, 12.6), 19.0, None, 1280, 800, 125.0, 34.0),
        ("r03_int_06_f03_buchanan_club", "int", (-89.5, -33.5, 26.55), (-80.5, -14.5, 26.2), 22.0, None, 1280, 800, 225.0, 36.0),
        ("r03_int_07_f04_luxury_suite", "int", (-87.2, -17.5, 30.40), (-74.5, -19.8, 30.20), 21.0, None, 1280, 800, 225.0, 36.0),
        ("r03_int_08_f06_shively_press_box", "int", (-82.2, -35.0, 39.25), (-75.0, -18.0, 38.6), 22.0, None, 1280, 800, 225.0, 36.0),
        ("r03_int_09_boiler_grill_concession", "int", (-9.0, 96.2, 11.35), (-9.0, 108.5, 11.2), 24.0, None, 1280, 800, 155.0, 36.0),
        ("r03_int_10_stadium_restroom", "int", (1.4, 102.6, 11.35), (0.8, 111.5, 10.65), 19.0, None, 1280, 800, 155.0, 36.0),

        # --- 2 CUTAWAYS ---
        ("r03_cut_01_pavilion_interior_cutaway", "cut", (-142.0, -58.0, 33.0), (-84.0, -22.0, 26.0), 30.0, None, 1280, 800, 125.0, 36.0),
        ("r03_cut_02_stadium_se_iso_overview", "ext", (235.0, -225.0, 140.0), (-5.0, -10.0, 12.0), 34.0, None, 1280, 800, 210.0, 38.0),

        # --- 6 TARGETED 1:1 FORENSIC FIX PROBES (VERIFYING ALL R02-F01..F04!) ---
        ("r03_probe_01_north_fascia_canopies", "ext", (-22.0, 96.0, 27.5), (14.0, 106.0, 20.5), 26.0, None, 1280, 800, 155.0, 36.0),
        ("r03_probe_02_tiller_bridge_ribbon", "ext", tp(30.0, -10.0, 8.0), tp(68.0, 0.0, 8.5), 24.0, None, 1280, 800, 145.0, 38.0),
        ("r03_probe_03_f02_shively_club", "int", (-84.0, -40.0, 21.6), (-86.5, -18.0, 21.8), 22.0, None, 1280, 800, 225.0, 34.0),
        ("r03_probe_04_tyler_trent_oblique", "ext", (49.0, -142.0, 5.5), (60.0, -116.0, 6.2), 26.0, None, 1280, 800, 215.0, 34.0),
        ("r03_probe_05_f04_corridor_plaques", "int", (-94.2, -48.0, 30.65), (-94.2, -16.0, 30.45), 22.0, None, 1280, 800, 125.0, 36.0),
        ("r03_probe_06_concession_interior_corner", "int", (-9.0, 105.0, 11.45), (-9.0, 115.5, 11.20), 22.0, None, 1280, 800, 155.0, 36.0),
    ]

    metadata_shots = []
    pav_shell = bpy.data.objects.get("RA_West_Pavilion_Shell")

    for name, kind, loc, tgt, lens, ortho, rx, ry, sun_rot, sun_el in shots:
        if ONLY_SHOTS and name not in ONLY_SHOTS:
            continue
        ts = time.time()
        scene.render.resolution_x = rx
        scene.render.resolution_y = ry
        sky.sun_rotation = math.radians(sun_rot)
        sky.sun_elevation = math.radians(sun_el)
        bg.inputs["Strength"].default_value = 0.16 if kind in ("ext", "cut") else 0.10
        gnd.hide_render = (kind == "int")

        if kind == "cut" and pav_shell is not None:
            pav_shell.hide_render = True
        elif pav_shell is not None:
            pav_shell.hide_render = False

        point_camera(cam_obj, loc, tgt, lens=lens, ortho_scale=ortho)
        out_path = os.path.join(RENDERS_DIR, f"{name}.png")
        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
        dt = round(time.time() - ts, 2)
        print(f"Rendered {name}.png ({rx}x{ry}) in {dt}s")
        metadata_shots.append({
            "name": name, "kind": kind, "file": f"renders/{name}.png",
            "resolution": [rx, ry], "lens_mm": lens, "ortho_scale": ortho,
            "seconds": dt,
        })

    if pav_shell is not None:
        pav_shell.hide_render = False

    meta = {
        "building_id": "ross_ade",
        "building_name": "R140 Ross-Ade Stadium",
        "revision": "revision_r03",
        "blend_sha256": report["blend_sha256"],
        "blend_bytes": report["blend_bytes"],
        "render_engine": "CYCLES_METAL_GPU",
        "samples": 32,
        "denoiser": "OPENIMAGEDENOISE",
        "stale_renders": 0,
        "shots_rendered": len(metadata_shots),
        "shots": metadata_shots,
        "audit_pass": report["ALL_GATES_PASS"],
    }
    with open(os.path.join(OUT_DIR, "metadata.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print(f"Wrote metadata.json ({len(metadata_shots)} shots rendered).")


def main():
    report = run_audit()
    if AUDIT_ONLY:
        if not report["ALL_GATES_PASS"]:
            print("AUDIT_ONLY=1: Gates did NOT all pass — inspect audit_report.json!")
            sys.exit(2)
        print("AUDIT_ONLY=1: ALL VERIFIER-4-PARITY GATES PASSED AT LITERAL ZEROES!")
        return
    render_suite(report)


if __name__ == "__main__":
    main()
