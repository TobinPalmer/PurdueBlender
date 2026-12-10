"""
Verifier-Parity Fresh-Open Forensic Audit & Cycles METAL GPU Render Suite
Building: R152 Bill and Sally Hanley Hall (HNLY) — massing_hanley_hall_c8a4551
Revision: revision_r02 (includes ALL verifier-3 forensic checks + 8 exact 1:1 review_r01 verification probes!)
"""
import hashlib
import json
import math
import os
import sys
from collections import deque
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
ASSET_ID = "massing_hanley_hall_c8a4551"
BLEND_PATH = os.path.join(ROOT_DIR, "modular", "buildings", f"{ASSET_ID}.blend")
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
EXT_DIR = os.path.join(OUT_DIR, "renders_exterior")
INT_DIR = os.path.join(OUT_DIR, "renders_interior")
PROBE_DIR = os.path.join(OUT_DIR, "renders_probes")

O_SP = (-801.410, -317.461)
TH_A = math.radians(13.86)
CA, SA = math.cos(TH_A), math.sin(TH_A)
O_GB = (-765.575, -308.617)
TH_B = math.radians(-1.14)
CB, SB = math.cos(TH_B), math.sin(TH_B)


def sp(u, v, z):
    return Vector((O_SP[0] + u * CA - v * SA, O_SP[1] + u * SA + v * CA, z))


def gb(u, v, z):
    return Vector((O_GB[0] + u * CB - v * SB, O_GB[1] + u * SB + v * CB, z))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ==============================================================================
# 1. VERIFIER-PARITY FRESH-OPEN FORENSIC AUDIT (26+ GATES!)
# ==============================================================================
def run_audit():
    scene = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")
    assert scene.name == f"Building_{ASSET_ID}", f"Bad scene name: {scene.name}"
    assert col is not None and len(bpy.data.collections) == 1, f"Bad collections: {[c.name for c in bpy.data.collections]}"
    assert root is not None and root.type == "EMPTY", "Missing AssetRoot"
    assert root.location.length < 1e-6, f"AssetRoot must be at identity (0,0,0), got {root.location}"

    meshes = [o for o in col.objects if o.type == "MESH"]
    lights = [o for o in col.objects if o.type == "LIGHT"]

    unparented = [o.name for o in col.objects if o != root and o.parent != root]
    stray_cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    stray_cf = [o.name for o in bpy.data.objects if o.type in ("CURVE", "FONT")]
    vis_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

    flat_mats, obj_brick, wave_wood, frosted_glass = [], [], [], []
    img_mat_names = set()
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            flat_mats.append(m.name)
            continue
        nodes = m.node_tree.nodes
        if len(nodes) <= 2:
            flat_mats.append(m.name)
        for n in nodes:
            if n.type == "TEX_IMAGE":
                img_mat_names.add(m.name)
            if n.type == "TEX_BRICK":
                for inp in n.inputs:
                    if inp.name == "Vector" and inp.is_linked and inp.links[0].from_socket.name == "Object":
                        obj_brick.append(m.name)
            if n.type == "TEX_WAVE" and any(k in m.name.lower() for k in ("wood", "oak", "walnut", "birch")):
                wave_wood.append(m.name)
            if n.type == "BSDF_PRINCIPLED" and m.name == "Mat_Glass_ClearVision":
                ri = n.inputs.get("Roughness")
                if ri is not None and (ri.is_linked or ri.default_value > 0.10):
                    frosted_glass.append((m.name, round(ri.default_value, 4), ri.is_linked))

    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None]
    tmp_imgs = []
    for im in bpy.data.images:
        if im.filepath and not im.filepath.startswith("//"):
            tmp_imgs.append(im.name)
        for pf in im.packed_files:
            if pf.filepath and not pf.filepath.startswith("//"):
                tmp_imgs.append(f"{im.name}:pf")

    xs, ys, zs = [], [], []
    non_manifold_edges = 0
    inverted_shells = []
    mirrored_img_uvs = []
    total_img_uv_faces = 0
    comp_list = []
    all_tris = []
    full_v, full_t = [], []

    for ob in meshes:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        mw = ob.matrix_world
        for v in bm.verts:
            p = mw @ v.co
            xs.append(p.x)
            ys.append(p.y)
            zs.append(p.z)
        for e in bm.edges:
            if not e.is_manifold:
                non_manifold_edges += 1
        uv_l = bm.loops.layers.uv.active
        if uv_l is not None:
            for f in bm.faces:
                mn = ob.data.materials[f.material_index].name if f.material_index < len(ob.data.materials) else ""
                if mn in img_mat_names:
                    total_img_uv_faces += 1
                    uvs = [lp[uv_l].uv for lp in f.loops]
                    s_area = sum(uvs[i][0] * uvs[(i + 1) % len(uvs)][1] - uvs[(i + 1) % len(uvs)][0] * uvs[i][1]
                                 for i in range(len(uvs)))
                    if s_area < -1e-7:
                        mirrored_img_uvs.append((ob.name, mn, f.index))
        visited = set()
        cid = 0
        for f in bm.faces:
            if f.index in visited:
                continue
            stack = [f]
            cfaces = []
            visited.add(f.index)
            while stack:
                cf = stack.pop()
                cfaces.append(cf)
                for e in cf.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            cverts = set(v for cf in cfaces for v in cf.verts)
            is_closed = all(len(e.link_faces) == 2 for cf in cfaces for e in cf.edges)
            wpts = [mw @ v.co for v in cverts]
            c_min = Vector((min(p.x for p in wpts), min(p.y for p in wpts), min(p.z for p in wpts)))
            c_max = Vector((max(p.x for p in wpts), max(p.y for p in wpts), max(p.z for p in wpts)))
            cent = (c_min + c_max) * 0.5
            if is_closed:
                vol6 = 0.0
                for cf in cfaces:
                    pts = [mw @ v.co - cent for v in cf.verts]
                    for i in range(1, len(pts) - 1):
                        vol6 += pts[0].dot(pts[i].cross(pts[i + 1]))
                if vol6 < -1e-8:
                    inverted_shells.append((ob.name, cid, round(vol6 / 6.0, 6), [round(cent.x, 2), round(cent.y, 2), round(cent.z, 2)]))
            cv_list, ct_idx, vmap = [], [], {}
            for cf in cfaces:
                mn = ob.data.materials[cf.material_index].name if cf.material_index < len(ob.data.materials) else ""
                fvs = list(cf.verts)
                nrm = (mw.to_3x3() @ cf.normal).normalized()
                for i in range(1, len(fvs) - 1):
                    tvs = (fvs[0], fvs[i], fvs[i + 1])
                    p0, p1, p2 = mw @ tvs[0].co, mw @ tvs[1].co, mw @ tvs[2].co
                    area = 0.5 * (p1 - p0).cross(p2 - p0).length
                    if area > 1e-7:
                        all_tris.append((ob.name, cid, mn, p0, p1, p2, nrm, area))
                        b = len(full_v)
                        full_v.extend((p0, p1, p2))
                        full_t.append((b, b + 1, b + 2))
                    ti = []
                    for tv in tvs:
                        if tv.index not in vmap:
                            vmap[tv.index] = len(cv_list)
                            cv_list.append(mw @ tv.co)
                        ti.append(vmap[tv.index])
                    ct_idx.append(tuple(ti))
            comp_list.append({"mesh": ob.name, "cid": cid, "z_min": c_min.z, "bmin": c_min, "bmax": c_max,
                              "verts": cv_list, "tris": ct_idx})
            cid += 1
        bm.free()

    # True Symmetric Component-Graph BFS Floating (>18 mm & >25 mm from z_min <= 0.12 m)
    def run_bfs(tol_m):
        CELL = 2.0
        grid = {}
        for i, c in enumerate(comp_list):
            for ix in range(int(math.floor((c["bmin"].x - tol_m) / CELL)), int(math.floor((c["bmax"].x + tol_m) / CELL)) + 1):
                for iy in range(int(math.floor((c["bmin"].y - tol_m) / CELL)), int(math.floor((c["bmax"].y + tol_m) / CELL)) + 1):
                    for iz in range(int(math.floor((c["bmin"].z - tol_m) / CELL)), int(math.floor((c["bmax"].z + tol_m) / CELL)) + 1):
                        grid.setdefault((ix, iy, iz), []).append(i)
        bvh_cache = {}
        def get_bvh(idx_c):
            if idx_c not in bvh_cache:
                bvh_cache[idx_c] = BVHTree.FromPolygons(comp_list[idx_c]["verts"], comp_list[idx_c]["tris"])
            return bvh_cache[idx_c]
        def touch(i, j):
            ci, cj = comp_list[i], comp_list[j]
            if (ci["bmax"].x + tol_m < cj["bmin"].x or cj["bmax"].x + tol_m < ci["bmin"].x or
                ci["bmax"].y + tol_m < cj["bmin"].y or cj["bmax"].y + tol_m < ci["bmin"].y or
                ci["bmax"].z + tol_m < cj["bmin"].z or cj["bmax"].z + tol_m < ci["bmin"].z):
                return False
            bi, bj = get_bvh(i), get_bvh(j)
            if bi.overlap(bj):
                return True
            for v in ci["verts"]:
                if bj.find_nearest(v, tol_m)[3] is not None:
                    return True
            for v in cj["verts"]:
                if bi.find_nearest(v, tol_m)[3] is not None:
                    return True
            return False
        grounded = set(i for i, c in enumerate(comp_list) if c["z_min"] <= 0.12)
        q = deque(grounded)
        while q:
            u = q.popleft()
            cu = comp_list[u]
            cands = set()
            for ix in range(int(math.floor((cu["bmin"].x - tol_m) / CELL)), int(math.floor((cu["bmax"].x + tol_m) / CELL)) + 1):
                for iy in range(int(math.floor((cu["bmin"].y - tol_m) / CELL)), int(math.floor((cu["bmax"].y + tol_m) / CELL)) + 1):
                    for iz in range(int(math.floor((cu["bmin"].z - tol_m) / CELL)), int(math.floor((cu["bmax"].z + tol_m) / CELL)) + 1):
                        for nb in grid.get((ix, iy, iz), ()):
                            if nb not in grounded:
                                cands.add(nb)
            for nb in cands:
                if touch(u, nb):
                    grounded.add(nb)
                    q.append(nb)
        return [(c["mesh"], c["cid"], round(c["z_min"], 3), [round(c["bmin"].x, 2), round(c["bmin"].y, 2)])
                for i, c in enumerate(comp_list) if i not in grounded]

    flt_18 = run_bfs(0.018)
    flt_25 = run_bfs(0.025)

    # True 3D-Grid AABB-Sweep Exact 2D-Clipped SAT (4 mm & 6 mm, dot >= 0.994, area >= 1e-5 m^2)
    tri_aabbs = [(min(t[3].x, t[4].x, t[5].x), max(t[3].x, t[4].x, t[5].x),
                  min(t[3].y, t[4].y, t[5].y), max(t[3].y, t[4].y, t[5].y),
                  min(t[3].z, t[4].z, t[5].z), max(t[3].z, t[4].z, t[5].z)) for t in all_tris]

    def run_sat(tol_m):
        SCELL = 1.5
        sgrid = {}
        for idx_t, bb in enumerate(tri_aabbs):
            for ix in range(int(math.floor((bb[0] - tol_m) / SCELL)), int(math.floor((bb[1] + tol_m) / SCELL)) + 1):
                for iy in range(int(math.floor((bb[2] - tol_m) / SCELL)), int(math.floor((bb[3] + tol_m) / SCELL)) + 1):
                    for iz in range(int(math.floor((bb[4] - tol_m) / SCELL)), int(math.floor((bb[5] + tol_m) / SCELL)) + 1):
                        sgrid.setdefault((ix, iy, iz), []).append(idx_t)
        seen = set()
        dm, cm, sm = [], [], []
        for bucket in sgrid.values():
            nb = len(bucket)
            if nb < 2:
                continue
            for a in range(nb):
                i = bucket[a]
                ti, bi = all_tris[i], tri_aabbs[i]
                for b in range(a + 1, nb):
                    j = bucket[b]
                    pk = (i, j) if i < j else (j, i)
                    if pk in seen:
                        continue
                    seen.add(pk)
                    tj = all_tris[j]
                    if ti[0] == tj[0] and ti[1] == tj[1]:
                        continue
                    bj = tri_aabbs[j]
                    if (bi[1] + tol_m < bj[0] or bj[1] + tol_m < bi[0] or
                        bi[3] + tol_m < bj[2] or bj[3] + tol_m < bi[2] or
                        bi[5] + tol_m < bj[4] or bj[5] + tol_m < bi[4]):
                        continue
                    if ti[6].dot(tj[6]) < 0.994:
                        continue
                    ci = (ti[3] + ti[4] + ti[5]) / 3.0
                    cj = (tj[3] + tj[4] + tj[5]) / 3.0
                    dp = abs((cj - ci).dot(ti[6]))
                    if dp > tol_m:
                        continue
                    n = ti[6]
                    ax = Vector((1, 0, 0)) if abs(n.x) < 0.8 else Vector((0, 1, 0))
                    ex = n.cross(ax).normalized()
                    ey = n.cross(ex).normalized()
                    def proj(ps): return [((p - ci).dot(ex), (p - ci).dot(ey)) for p in ps]
                    def ccw(p):
                        s = sum(p[k][0] * p[(k + 1) % len(p)][1] - p[(k + 1) % len(p)][0] * p[k][1] for k in range(len(p)))
                        return p if s > 0 else list(reversed(p))
                    def clip(subj, clp):
                        out = list(subj)
                        for k in range(len(clp)):
                            ca, cb = clp[k], clp[(k + 1) % len(clp)]
                            ed = (cb[0] - ca[0], cb[1] - ca[1])
                            inp, out = out, []
                            if not inp:
                                break
                            s = inp[-1]
                            for e in inp:
                                ei = ed[0] * (e[1] - ca[1]) - ed[1] * (e[0] - ca[0]) >= 0
                                si = ed[0] * (s[1] - ca[1]) - ed[1] * (s[0] - ca[0]) >= 0
                                if ei:
                                    if not si:
                                        dc, dpt = (ca[0] - cb[0], ca[1] - cb[1]), (s[0] - e[0], s[1] - e[1])
                                        den = dc[0] * dpt[1] - dc[1] * dpt[0]
                                        if abs(den) > 1e-12:
                                            n1, n2 = ca[0] * cb[1] - ca[1] * cb[0], s[0] * e[1] - s[1] * e[0]
                                            out.append(((n1 * dpt[0] - n2 * dc[0]) / den, (n1 * dpt[1] - n2 * dc[1]) / den))
                                    out.append(e)
                                elif si:
                                    dc, dpt = (ca[0] - cb[0], ca[1] - cb[1]), (s[0] - e[0], s[1] - e[1])
                                    den = dc[0] * dpt[1] - dc[1] * dpt[0]
                                    if abs(den) > 1e-12:
                                        n1, n2 = ca[0] * cb[1] - ca[1] * cb[0], s[0] * e[1] - s[1] * e[0]
                                        out.append(((n1 * dpt[0] - n2 * dc[0]) / den, (n1 * dpt[1] - n2 * dc[1]) / den))
                                s = e
                        return out
                    inter = clip(ccw(proj((ti[3], ti[4], ti[5]))), ccw(proj((tj[3], tj[4], tj[5]))))
                    if len(inter) < 3:
                        continue
                    ov = 0.5 * abs(sum(inter[k][0] * inter[(k + 1) % len(inter)][1] - inter[(k + 1) % len(inter)][0] * inter[k][1]
                                       for k in range(len(inter))))
                    if ov < 1e-5:
                        continue
                    rec = (ti[0], tj[0], ti[2], tj[2], round(dp * 1000.0, 2), round(ov * 1e4, 2),
                           [round(ci.x, 2), round(ci.y, 2), round(ci.z, 2)])
                    if ti[0] != tj[0]:
                        dm.append(rec)
                    elif ti[2] != tj[2]:
                        cm.append(rec)
                    else:
                        sm.append(rec)
        return dm, cm, sm

    s4_d, s4_c, s4_s = run_sat(0.004)
    s6_d, s6_c, s6_s = run_sat(0.006)

    # Blocked glazing & Interior Sky Leak checks
    op_v, op_t, glass_panes = [], [], []
    for ob in meshes:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        mw = ob.matrix_world
        for f in bm.faces:
            mn = ob.data.materials[f.material_index].name if f.material_index < len(ob.data.materials) else ""
            pts = [mw @ v.co for v in f.verts]
            nrm = (mw.to_3x3() @ f.normal).normalized()
            if "Glass" in mn:
                if f.calc_area() > 0.08:
                    glass_panes.append((ob.name, mn, sum(pts, Vector()) / len(pts), nrm))
            else:
                b = len(op_v)
                op_v.extend(pts)
                for k in range(1, len(pts) - 1):
                    op_t.append((b, b + k, b + k + 1))
        bm.free()
    bvh_op = BVHTree.FromPolygons(op_v, op_t)
    full_bvh = BVHTree.FromPolygons(full_v, full_t)

    blocked_glaze = []
    for obn, mn, cent, nrm in glass_panes:
        if (bvh_op.ray_cast(cent + nrm * 0.015, nrm, 0.12)[0] is not None and
            bvh_op.ray_cast(cent - nrm * 0.015, -nrm, 0.12)[0] is not None):
            blocked_glaze.append((obn, mn, [round(cent.x, 2), round(cent.y, 2), round(cent.z, 2)]))

    probe_pts = [
        ("1F_Lobby", gb(4.5, 4.5, 1.5)), ("1F_NE_Class", gb(4.5, 23.0, 1.5)),
        ("1F_V3_Class1", gb(-21.5, 19.5, 1.5)), ("1F_V3_Class2", gb(-9.5, 20.0, 1.5)),
        ("1F_Spine_Corr", sp(20.0, 8.9, 1.5)), ("2F_MFRI_210", gb(4.5, 5.0, 6.2)),
        ("2F_Skybridge", gb(10.8, 16.8, 6.2)), ("2F_DeptHead", gb(4.5, 23.0, 6.2)),
        ("2F_Spine_Off", sp(18.0, 4.0, 6.2)), ("3F_Boardroom", gb(4.5, 5.0, 10.8)),
        ("3F_Grad_336", sp(26.5, 14.0, 10.8)), ("3F_SW_Suite", sp(5.0, 4.0, 10.8)),
    ]
    sky_leaks = []
    for nm, pt in probe_pts:
        if bvh_op.ray_cast(pt, Vector((0, 0, 1)), 40.0)[0] is None:
            sky_leaks.append(nm)

    # Exact Verifier-3 Forensic R152 Checks!
    # A) 3F North inside-corner leak check
    f3_hinge_leaks = []
    for ax in (-766.5, -765.5, -764.5, -763.5):
        for ay in (-294.0, -292.5, -291.0):
            for az in (10.2, 11.2, 12.2):
                for ang_deg in range(0, 360, 10):
                    ang = math.radians(ang_deg)
                    d = Vector((math.cos(ang), math.sin(ang), 0.0))
                    if full_bvh.ray_cast(Vector((ax, ay, az)), d, 60.0)[0] is None:
                        f3_hinge_leaks.append({"orig": [ax, ay, az], "ang_deg": ang_deg})

    # B) 1F ceiling hole grid check
    f1_ceiling_holes = []
    for ix in range(-795, -756, 1):
        for iy in range(-310, -285, 1):
            loc_d = full_bvh.ray_cast(Vector((float(ix), float(iy), 1.5)), Vector((0.0, 0.0, -1.0)), 2.0)[0]
            if loc_d is not None and 0.05 <= loc_d.z <= 0.25:
                if full_bvh.ray_cast(Vector((float(ix), float(iy), 1.5)), Vector((0.0, 0.0, 1.0)), 3.0)[0] is None:
                    f1_ceiling_holes.append([ix, iy])

    # C) Sealed room horizontal escape checks
    def check_room_escape(pt_xyz):
        v = Vector(pt_xyz)
        max_d = 0.0
        esc_count = 0
        for deg in range(0, 360, 5):
            ang = math.radians(deg)
            d = Vector((math.cos(ang), math.sin(ang), 0.0))
            loc, _, _, hd = full_bvh.ray_cast(v, d, 25.0)
            dist = 25.0 if loc is None else hd
            if dist > max_d:
                max_d = dist
            if dist > 4.5:
                esc_count += 1
        return {"origin": pt_xyz, "max_ray_m": round(max_d, 2), "rays_gt_4_5m": esc_count}

    sealed_room_checks = {
        "2F_north_coding_lab": check_room_escape([-789.0, -298.8, 5.8]),
        "2F_north_copy_room": check_room_escape([-785.0, -298.0, 5.8]),
        "3F_north_aging_lounge": check_room_escape([-787.0, -298.5, 10.5]),
    }
    sealed_rooms_count = sum(1 for v in sealed_room_checks.values() if v["max_ray_m"] <= 4.5)

    report = {
        "asset_file": f"modular/buildings/{ASSET_ID}.blend",
        "asset_sha256": sha256_file(BLEND_PATH),
        "asset_bytes": os.path.getsize(BLEND_PATH),
        "scene_name": scene.name,
        "collections": [c.name for c in bpy.data.collections],
        "root_name": root.name,
        "bounds_world": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
        },
        "object_counts": {"total": len(col.objects), "meshes": len(meshes), "lights": len(lights)},
        "geometry": {"verts": sum(len(o.data.vertices) for o in meshes),
                     "polys": sum(len(o.data.polygons) for o in meshes),
                     "tris": len(all_tris), "components": len(comp_list)},
        "gates": {
            "unparented_objects": len(unparented),
            "stray_cameras": len(stray_cams),
            "stray_curves_fonts": len(stray_cf),
            "visible_area_lights": len(vis_lights),
            "flat_2node_shaders": len(flat_mats),
            "object_coord_texbrick": len(obj_brick),
            "wave_wood_shaders": len(wave_wood),
            "frosted_clear_glass": len(frosted_glass),
            "unpacked_images": len(unpacked_imgs),
            "tmp_image_paths": len(tmp_imgs),
            "packed_images": len(bpy.data.images),
            "min_z_below_zero": 1 if min(zs) < -1e-4 else 0,
            "footprint_x_max_exceeded": 1 if max(xs) > -752.75 else 0,
            "non_manifold_edges": non_manifold_edges,
            "inverted_closed_shells": len(inverted_shells),
            "total_image_textured_faces": total_img_uv_faces,
            "mirrored_uv_face_count": len(mirrored_img_uvs),
            "sat_4mm": {"diff_mesh": len(s4_d), "cross_mat": len(s4_c), "same_mat": len(s4_s)},
            "sat_6mm": {"diff_mesh": len(s6_d), "cross_mat": len(s6_c), "same_mat": len(s6_s)},
            "bfs_floating_18mm": len(flt_18),
            "bfs_floating_25mm": len(flt_25),
            "glass_faces_checked": len(glass_panes),
            "blocked_glazing": len(blocked_glaze),
            "sky_leaks": len(sky_leaks),
            "f3_hinge_open_exterior_rays": len(f3_hinge_leaks),
            "f1_ceiling_hole_grid_hits": len(f1_ceiling_holes),
            "sealed_rooms_count": sealed_rooms_count,
        },
        "forensic_r152_checks": {
            "f3_hinge_leak_samples": f3_hinge_leaks[:15],
            "f1_ceiling_hole_samples": f1_ceiling_holes[:20],
            "sealed_room_checks": sealed_room_checks,
        },
        "details": {
            "inverted_shells": inverted_shells[:15],
            "mirrored_uv_faces": mirrored_img_uvs[:15],
            "sat_6mm_diff": s6_d[:15],
            "sat_6mm_cross": s6_c[:15],
            "sat_6mm_same": s6_s[:15],
            "bfs_floating_18mm": flt_18[:20],
            "blocked_glazing": blocked_glaze[:15],
            "sky_leaks": sky_leaks,
        },
    }
    with open(os.path.join(OUT_DIR, "audit_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print("BOUNDS:", report["bounds_world"])
    print(json.dumps(report["gates"], indent=2))
    print("SEALED ROOM CHECKS:", json.dumps(sealed_room_checks, indent=2))
    if inverted_shells:
        print("INVERTED:", inverted_shells[:8])
    if mirrored_img_uvs:
        print("MIRRORED UVS:", mirrored_img_uvs[:8])
    if flt_18:
        print("FLOATING 18MM:", flt_18[:10])
    if s6_d or s6_c or s6_s:
        print("SAT 6MM:", (s6_d[:5], s6_c[:5], s6_s[:5]))
    if blocked_glaze:
        print("BLOCKED GLAZING:", blocked_glaze[:8])
    if sky_leaks:
        print("SKY LEAKS:", sky_leaks)
    if f3_hinge_leaks:
        print("F3 HINGE LEAKS:", f3_hinge_leaks[:8])
    if f1_ceiling_holes:
        print("F1 CEILING HOLES:", f1_ceiling_holes[:10])
    return report


# ==============================================================================
# 2. CYCLES METAL GPU RENDER SUITE (9 EXT + 10 INT + 3 CUTAWAYS + 8 PROBES = 30 VIEWS!)
# ==============================================================================
def setup_cycles(samples=48, res_x=1280, res_y=800):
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
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0


def set_world(mode="daylight", sun_az=math.radians(155), sun_el=math.radians(38), strength=0.13):
    sc = bpy.context.scene
    w = bpy.data.worlds.new(f"W_{mode}")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    if mode == "daylight":
        sky = nt.nodes.new("ShaderNodeTexSky")
        sky.sky_type = "MULTIPLE_SCATTERING"
        sky.sun_disc = True
        sky.sun_elevation = sun_el
        sky.sun_rotation = sun_az
        sky.air_density = 1.2
        bg.inputs["Strength"].default_value = strength
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.015, 0.020, 0.028, 1.0)
        bg.inputs["Strength"].default_value = 1.0
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.world = w


def add_ground_plane():
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=240.0)
    me = bpy.data.meshes.new("TempGround")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("TempGroundMat")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.28, 0.30, 0.25, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.90
    me.materials.append(m)
    ob = bpy.data.objects.new("TempGround", me)
    ob.location = (-779.0, -298.0, -0.006)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def render_cam(cam_obj, loc, target, out_path, lens=28.0, ortho=False, ortho_scale=64.0):
    cam_obj.location = loc
    q = (target - loc).to_track_quat("-Z", "Y")
    cam_obj.rotation_euler = q.to_euler()
    cam_obj.data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.1
    cam_obj.data.clip_end = 500.0
    bpy.context.scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered: {out_path}")


def run_renders(report, only_set=None):
    os.makedirs(EXT_DIR, exist_ok=True)
    os.makedirs(INT_DIR, exist_ok=True)
    os.makedirs(PROBE_DIR, exist_ok=True)
    setup_cycles(samples=40, res_x=1280, res_y=800)

    cam_d = bpy.data.cameras.new("TempCam")
    cam = bpy.data.objects.new("TempCam", cam_d)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    gnd = add_ground_plane()

    # 9 EXTERIOR VIEWS matching SP-SRC-01..12 primary viewpoints!
    ext_specs = [
        ("ext_01_se_hero_src01.png", gb(22.0, -22.0, 3.8), gb(-6.0, 4.0, 6.8), 26.0, "daylight", 155, 38, False, 0),
        ("ext_02_east_canopy_skybridge_src01c.png", gb(21.5, -5.5, 3.2), gb(9.5, 9.5, 5.8), 28.0, "daylight", 140, 36, False, 0),
        ("ext_03_south_spine_kink_src01b.png", gb(6.5, -24.5, 3.5), sp(24.0, 0.0, 7.0), 28.0, "daylight", 175, 38, False, 0),
        ("ext_04_north_playground_src03.png", gb(-24.0, 46.0, 3.6), gb(-6.0, 21.0, 6.8), 26.0, "daylight", 35, 42, False, 0),
        ("ext_05_west_turnaround_stairs_src05.png", sp(-4.5, 22.5, 2.8), sp(9.2, 16.5, 3.2), 28.0, "daylight", 240, 38, False, 0),
        ("ext_06_sw_nose_elevation.png", sp(-26.0, -14.0, 5.0), sp(6.0, 5.0, 7.2), 28.0, "daylight", 225, 36, False, 0),
        ("ext_07_aerial_se_iso.png", gb(42.0, -40.0, 36.0), gb(-10.0, 8.0, 6.5), 32.0, "daylight", 155, 42, False, 0),
        ("ext_08_aerial_nw_iso.png", gb(-52.0, 56.0, 36.0), gb(-10.0, 10.0, 6.5), 32.0, "daylight", 310, 42, False, 0),
        ("ext_09_top_down_roof_plan_src08.png", Vector((-779.0, -298.5, 75.0)), Vector((-779.0, -298.5, 10.0)), 35.0, "daylight", 165, 52, True, 66.0),
    ]
    ext_files = []
    for fname, loc, tgt, lens, wmode, az, el, is_ortho, oscale in ext_specs:
        ext_files.append(fname)
        if only_set and fname not in only_set:
            continue
        set_world(wmode, math.radians(az), math.radians(el))
        render_cam(cam, loc, tgt, os.path.join(EXT_DIR, fname), lens=lens, ortho=is_ortho, ortho_scale=oscale)

    # 10 INTERIOR VIEWS (re-framed int_04 ADA Restroom cleanly showing 4-wall wainscot tile, vanity & open ADA stall!)
    set_world("daylight", math.radians(155), math.radians(38))
    int_specs = [
        ("int_01_f1_east_lobby_src07.png", gb(7.2, 1.8, 1.65), gb(3.2, 8.2, 1.75), 22.0),
        ("int_02_f1_mcdls_classroom.png", gb(1.2, 20.2, 1.55), gb(5.4, 24.4, 1.25), 22.0),
        ("int_03_f1_observation_corridor.png", sp(14.8, 15.2, 1.65), sp(21.0, 17.5, 1.45), 24.0),
        ("int_04_f1_ada_restroom.png", sp(18.55, 11.90, 1.50), sp(16.20, 12.10, 1.05), 18.0),
        ("int_05_f1_east_stairwell_elevator.png", gb(1.8, 13.8, 1.75), gb(5.8, 15.6, 1.60), 22.0),
        ("int_06_f2_mfri_210_conference.png", gb(1.8, 1.6, 6.45), gb(5.2, 7.6, 6.20), 22.0),
        ("int_07_f2_skybridge_gallery.png", gb(7.95, 17.45, 6.45), gb(11.6, 16.55, 6.25), 22.0),
        ("int_08_f2_faculty_office.png", sp(15.2, 6.4, 6.35), sp(18.2, 3.0, 5.95), 20.0),
        ("int_09_f3_clerestory_boardroom.png", gb(1.4, 1.8, 11.15), gb(4.8, 7.8, 10.90), 22.0),
        ("int_10_f3_grad_commons_rm336.png", sp(29.8, 11.8, 11.15), sp(23.5, 14.2, 10.95), 22.0),
    ]
    int_files = []
    for fname, loc, tgt, lens in int_specs:
        int_files.append(fname)
        if only_set and fname not in only_set:
            continue
        render_cam(cam, loc, tgt, os.path.join(INT_DIR, fname), lens=lens)

    # 8 EXACT 1:1 VERIFICATION PROBES matching review_r01/inspect_and_render.py coordinates (R01-F01..R01-F07)!
    probe_specs = [
        ("probe_01_ext_north_kink_3f_sealed.png", Vector((-776.0, -271.0, 9.5)), Vector((-765.5, -291.0, 10.5)), 40.0, 35.0),
        ("probe_02_ext_west_entry_stairs_rail.png", Vector((-810.0, -296.0, 2.5)), Vector((-796.5, -303.0, 3.0)), 34.0, 130.0),
        ("probe_03_ext_roof_ribs_dark_epdm.png", Vector((-798.0, -264.0, 30.0)), Vector((-775.0, -300.0, 14.0)), 34.0, 160.0),
        ("probe_04_int_f3_corner_sealed.png", Vector((-760.5, -304.0, 11.2)), Vector((-766.5, -291.5, 11.2)), 26.0, 200.0),
        ("probe_05_int_f1_corridor_ceiling_fixed.png", Vector((-781.0, -297.5, 2.2)), Vector((-765.0, -293.0, 3.2)), 24.0, 200.0),
        ("probe_06_int_f1_lobby_ficus_chairs.png", Vector((-759.5, -306.5, 1.8)), Vector((-761.0, -299.5, 1.6)), 28.0, 200.0),
        ("probe_07_int_f1_restroom_tile_vanity.png", Vector((-786.1, -302.3, 1.55)), Vector((-788.4, -301.2, 1.15)), 20.0, 200.0),
        ("probe_08_int_f1_east_stairwell_shaft.png", Vector((-759.2, -297.2, 1.8)), Vector((-757.5, -294.2, 2.8)), 22.0, 200.0),
    ]
    probe_files = []
    for fname, loc, tgt, lens, az in probe_specs:
        probe_files.append(fname)
        if only_set and fname not in only_set:
            continue
        set_world("daylight", math.radians(az), math.radians(38), strength=0.14)
        render_cam(cam, loc, tgt, os.path.join(PROBE_DIR, fname), lens=lens)

    # 3 UNCROPPED HORIZONTAL FLOORPLAN CUTAWAYS (1F, 2F, 3F)
    set_world("cutaway")
    gnd.hide_render = True
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    orig_meshes = [o for o in col.objects if o.type == "MESH"]
    lt_d = bpy.data.lights.new("CutFill", type="SUN")
    lt_d.energy = 2.6
    lt_o = bpy.data.objects.new("CutFill", lt_d)
    lt_o.rotation_euler = (math.radians(16), math.radians(12), 0.0)
    bpy.context.scene.collection.objects.link(lt_o)

    for cname, z_cut in [("int_cut_01_floor1.png", 2.85), ("int_cut_02_floor2.png", 7.45), ("int_cut_03_floor3.png", 12.15)]:
        int_files.append(cname)
        if only_set and cname not in only_set:
            continue
        temp_objs = []
        for ob in orig_meshes:
            ob.hide_render = True
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bm.transform(ob.matrix_world)
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(-779.0, -298.5, z_cut), plane_no=(0.0, 0.0, 1.0),
                                   clear_outer=True, clear_inner=False)
            me = bpy.data.meshes.new(f"Cut_{ob.name}")
            bm.to_mesh(me)
            bm.free()
            for mat in ob.data.materials:
                me.materials.append(mat)
            co = bpy.data.objects.new(f"Cut_{ob.name}", me)
            bpy.context.scene.collection.objects.link(co)
            temp_objs.append(co)
        render_cam(cam, Vector((-779.0, -298.5, z_cut + 65.0)), Vector((-779.0, -298.5, z_cut - 2.0)),
                   os.path.join(INT_DIR, cname), ortho=True, ortho_scale=64.0)
        for co in temp_objs:
            bpy.data.objects.remove(co, do_unlink=True)
        for ob in orig_meshes:
            ob.hide_render = False

    meta = {
        "building_id": ASSET_ID,
        "registry_id": "R152",
        "revision": "revision_r02",
        "asset_file": report["asset_file"],
        "asset_sha256": report["asset_sha256"],
        "asset_bytes": report["asset_bytes"],
        "bounds_world": report["bounds_world"],
        "object_counts": report["object_counts"],
        "geometry": report["geometry"],
        "gates": report["gates"],
        "renders_exterior": ext_files,
        "renders_interior": int_files,
        "renders_probes": probe_files,
    }
    with open(os.path.join(OUT_DIR, "metadata.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print("Saved revision_r02 metadata.json successfully!")


if __name__ == "__main__":
    audit_only = "--audit-only" in sys.argv
    only_set = None
    for arg in sys.argv:
        if arg.startswith("--only="):
            only_set = set(x.strip() for x in arg.split("=", 1)[1].split(",") if x.strip())
    rep = run_audit()
    if not audit_only:
        run_renders(rep, only_set=only_set)
