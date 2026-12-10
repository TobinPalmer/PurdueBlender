"""
Verifier-Parity Fresh-Open Audit & Cycles METAL GPU Render Suite
Building: R144 Wood Street Parking Garage (PGW) — massing_wood_street_garage_pgw_2fa056e
Revision: revision_r02 (addresses review_r01 F01-F05)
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
ASSET_ID = "massing_wood_street_garage_pgw_2fa056e"
BLEND_PATH = os.path.join(ROOT_DIR, "modular", "buildings", f"{ASSET_ID}.blend")
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
EXT_DIR = os.path.join(OUT_DIR, "renders_exterior")
INT_DIR = os.path.join(OUT_DIR, "renders_interior")

CX, CY = 1.262766, -0.074881
THETA = math.radians(-0.4838)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uvz(u, v, z):
    return Vector((CX + u * COS_T + v * SIN_T, CY - u * SIN_T + v * COS_T, z))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ==============================================================================
# 1. VERIFIER-PARITY FRESH-OPEN TECHNICAL & GEOMETRY AUDIT
# ==============================================================================
def run_audit():
    scene = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")
    assert scene.name == f"Building_{ASSET_ID}", f"Bad scene name: {scene.name}"
    assert col is not None and len(bpy.data.collections) == 1, f"Bad collections: {[c.name for c in bpy.data.collections]}"
    assert root is not None and root.type == "EMPTY", "Missing AssetRoot"

    meshes = [o for o in col.objects if o.type == "MESH"]
    lights = [o for o in col.objects if o.type == "LIGHT"]

    unparented = [o.name for o in col.objects if o != root and o.parent != root]
    stray_cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    stray_cf = [o.name for o in bpy.data.objects if o.type in ("CURVE", "FONT")]
    vis_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

    flat_mats = []
    obj_brick = []
    wave_wood = []
    frosted_clear_glass = []
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            flat_mats.append(m.name)
            continue
        nodes = m.node_tree.nodes
        if len(nodes) <= 2:
            flat_mats.append(m.name)
        for n in nodes:
            if n.type == "TEX_BRICK":
                for inp in n.inputs:
                    if inp.name == "Vector" and inp.is_linked:
                        src = inp.links[0].from_socket
                        if src.name == "Object":
                            obj_brick.append(m.name)
            if n.type == "TEX_WAVE" and any(k in m.name.lower() for k in ("wood", "oak", "walnut")):
                wave_wood.append(m.name)
            if n.type == "BSDF_PRINCIPLED" and m.name in ("Mat_Glass_ClearLobby", "Mat_Glass_SmokedBronze"):
                r_inp = n.inputs.get("Roughness")
                if r_inp is not None and (r_inp.is_linked or r_inp.default_value > 0.10):
                    frosted_clear_glass.append((m.name, round(r_inp.default_value, 4), r_inp.is_linked))

    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None]
    tmp_imgs = []
    for im in bpy.data.images:
        if im.filepath and not im.filepath.startswith("//") and (im.filepath.startswith("/tmp") or os.path.isabs(im.filepath)):
            tmp_imgs.append(im.name)
        for pf in im.packed_files:
            if pf.filepath and not pf.filepath.startswith("//") and (pf.filepath.startswith("/tmp") or os.path.isabs(pf.filepath)):
                tmp_imgs.append(f"{im.name}:pf")

    # Bounds & geometry extraction
    xs, ys, zs = [], [], []
    non_manifold_edges = 0
    inverted_shells = []
    mirrored_art = []

    comp_list = []
    all_tris_for_sat = []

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

        # Mirrored UV check on Sign materials
        uv_l = bm.loops.layers.uv.active
        if uv_l is not None:
            for f in bm.faces:
                m_name = ob.data.materials[f.material_index].name if f.material_index < len(ob.data.materials) else ""
                if m_name.startswith("Mat_Sign_"):
                    uvs = [lp[uv_l].uv for lp in f.loops]
                    s_area = 0.0
                    for i in range(len(uvs)):
                        u0, v0 = uvs[i]
                        u1, v1 = uvs[(i + 1) % len(uvs)]
                        s_area += u0 * v1 - u1 * v0
                    if s_area < -1e-7:
                        mirrored_art.append((ob.name, m_name, f.index))

        # Connected components via face adjacency
        visited = set()
        cid = 0
        for f in bm.faces:
            if f.index in visited:
                continue
            stack = [f]
            comp_faces = []
            visited.add(f.index)
            while stack:
                cf = stack.pop()
                comp_faces.append(cf)
                for e in cf.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            comp_verts = set(v for cf in comp_faces for v in cf.verts)
            is_closed = all(len(e.link_faces) == 2 for cf in comp_faces for e in cf.edges)
            w_pts = [mw @ v.co for v in comp_verts]
            c_min = Vector((min(p.x for p in w_pts), min(p.y for p in w_pts), min(p.z for p in w_pts)))
            c_max = Vector((max(p.x for p in w_pts), max(p.y for p in w_pts), max(p.z for p in w_pts)))
            centroid = (c_min + c_max) * 0.5
            if is_closed:
                vol6 = 0.0
                for cf in comp_faces:
                    pts = [mw @ v.co - centroid for v in cf.verts]
                    for i in range(1, len(pts) - 1):
                        vol6 += pts[0].dot(pts[i].cross(pts[i + 1]))
                if vol6 < -1e-8:
                    inverted_shells.append((ob.name, cid, round(vol6 / 6.0, 6)))

            c_verts_list = []
            c_tris_idx = []
            v_map = {}
            for cf in comp_faces:
                m_name = ob.data.materials[cf.material_index].name if cf.material_index < len(ob.data.materials) else ""
                fvs = list(cf.verts)
                nrm = (mw.to_3x3() @ cf.normal).normalized()
                for i in range(1, len(fvs) - 1):
                    tri_v = (fvs[0], fvs[i], fvs[i + 1])
                    p0, p1, p2 = mw @ tri_v[0].co, mw @ tri_v[1].co, mw @ tri_v[2].co
                    area = 0.5 * (p1 - p0).cross(p2 - p0).length
                    if area > 1e-7:
                        all_tris_for_sat.append((ob.name, cid, m_name, p0, p1, p2, nrm, area))
                    idx_t = []
                    for tv in tri_v:
                        if tv.index not in v_map:
                            v_map[tv.index] = len(c_verts_list)
                            c_verts_list.append(mw @ tv.co)
                        idx_t.append(v_map[tv.index])
                    c_tris_idx.append(tuple(idx_t))
            comp_list.append({
                "mesh": ob.name,
                "cid": cid,
                "z_min": c_min.z,
                "z_max": c_max.z,
                "bmin": c_min,
                "bmax": c_max,
                "verts": c_verts_list,
                "tris": c_tris_idx,
            })
            cid += 1
        bm.free()

    # True Component-Graph BFS Floating Check (> 18 mm from z_min <= 0.018 m)
    TOL_BFS = 0.018
    CELL = 2.5
    grid = {}
    for idx_c, c in enumerate(comp_list):
        ix0 = int(math.floor((c["bmin"].x - TOL_BFS) / CELL))
        ix1 = int(math.floor((c["bmax"].x + TOL_BFS) / CELL))
        iy0 = int(math.floor((c["bmin"].y - TOL_BFS) / CELL))
        iy1 = int(math.floor((c["bmax"].y + TOL_BFS) / CELL))
        iz0 = int(math.floor((c["bmin"].z - TOL_BFS) / CELL))
        iz1 = int(math.floor((c["bmax"].z + TOL_BFS) / CELL))
        for ix in range(ix0, ix1 + 1):
            for iy in range(iy0, iy1 + 1):
                for iz in range(iz0, iz1 + 1):
                    grid.setdefault((ix, iy, iz), []).append(idx_c)

    bvh_cache = {}

    def get_bvh(idx_c):
        if idx_c not in bvh_cache:
            c = comp_list[idx_c]
            bvh_cache[idx_c] = BVHTree.FromPolygons(c["verts"], c["tris"])
        return bvh_cache[idx_c]

    def comps_touch(i, j):
        ci, cj = comp_list[i], comp_list[j]
        if (ci["bmax"].x + TOL_BFS < cj["bmin"].x or cj["bmax"].x + TOL_BFS < ci["bmin"].x or
            ci["bmax"].y + TOL_BFS < cj["bmin"].y or cj["bmax"].y + TOL_BFS < ci["bmin"].y or
            ci["bmax"].z + TOL_BFS < cj["bmin"].z or cj["bmax"].z + TOL_BFS < ci["bmin"].z):
            return False
        bi, bj = get_bvh(i), get_bvh(j)
        if bi.overlap(bj):
            return True
        for v in ci["verts"]:
            _, _, _, d = bj.find_nearest(v, TOL_BFS)
            if d is not None and d <= TOL_BFS:
                return True
        for v in cj["verts"]:
            _, _, _, d = bi.find_nearest(v, TOL_BFS)
            if d is not None and d <= TOL_BFS:
                return True
        return False

    grounded = set(i for i, c in enumerate(comp_list) if c["z_min"] <= TOL_BFS)
    q = deque(grounded)
    while q:
        u = q.popleft()
        cu = comp_list[u]
        ix0 = int(math.floor((cu["bmin"].x - TOL_BFS) / CELL))
        ix1 = int(math.floor((cu["bmax"].x + TOL_BFS) / CELL))
        iy0 = int(math.floor((cu["bmin"].y - TOL_BFS) / CELL))
        iy1 = int(math.floor((cu["bmax"].y + TOL_BFS) / CELL))
        iz0 = int(math.floor((cu["bmin"].z - TOL_BFS) / CELL))
        iz1 = int(math.floor((cu["bmax"].z + TOL_BFS) / CELL))
        cands = set()
        for ix in range(ix0, ix1 + 1):
            for iy in range(iy0, iy1 + 1):
                for iz in range(iz0, iz1 + 1):
                    for nb in grid.get((ix, iy, iz), ()):
                        if nb not in grounded:
                            cands.add(nb)
        for nb in cands:
            if comps_touch(u, nb):
                grounded.add(nb)
                q.append(nb)

    floating = []
    for i, c in enumerate(comp_list):
        if i not in grounded:
            floating.append((c["mesh"], c["cid"], round(c["z_min"], 3), [round(c["bmin"].x, 2), round(c["bmin"].y, 2)]))

    # Exact AABB-Sweep 2D-Clipped Coplanar SAT Check (4 mm & 6 mm, area >= 1e-5 m^2 = 0.1 cm^2)
    tri_aabbs = []
    for t in all_tris_for_sat:
        p0, p1, p2 = t[3], t[4], t[5]
        tri_aabbs.append((
            min(p0.x, p1.x, p2.x), max(p0.x, p1.x, p2.x),
            min(p0.y, p1.y, p2.y), max(p0.y, p1.y, p2.y),
            min(p0.z, p1.z, p2.z), max(p0.z, p1.z, p2.z),
        ))

    def run_sat(tol_m):
        SCELL = 1.5
        sgrid = {}
        for idx_t, bb in enumerate(tri_aabbs):
            for ix in range(int(math.floor((bb[0] - tol_m) / SCELL)), int(math.floor((bb[1] + tol_m) / SCELL)) + 1):
                for iy in range(int(math.floor((bb[2] - tol_m) / SCELL)), int(math.floor((bb[3] + tol_m) / SCELL)) + 1):
                    for iz in range(int(math.floor((bb[4] - tol_m) / SCELL)), int(math.floor((bb[5] + tol_m) / SCELL)) + 1):
                        sgrid.setdefault((ix, iy, iz), []).append(idx_t)
        seen_pairs = set()
        diff_mesh, cross_mat, same_mat = [], [], []
        for bucket in sgrid.values():
            nb = len(bucket)
            if nb < 2:
                continue
            for a in range(nb):
                i = bucket[a]
                ti = all_tris_for_sat[i]
                bi = tri_aabbs[i]
                for b in range(a + 1, nb):
                    j = bucket[b]
                    pk = (i, j) if i < j else (j, i)
                    if pk in seen_pairs:
                        continue
                    seen_pairs.add(pk)
                    tj = all_tris_for_sat[j]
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
                    d_plane = abs((cj - ci).dot(ti[6]))
                    if d_plane > tol_m:
                        continue
                    n = ti[6]
                    ax = Vector((1, 0, 0)) if abs(n.x) < 0.8 else Vector((0, 1, 0))
                    ex = n.cross(ax).normalized()
                    ey = n.cross(ex).normalized()

                    def proj(tri_pts):
                        return [((p - ci).dot(ex), (p - ci).dot(ey)) for p in tri_pts]

                    def ensure_ccw(p):
                        s = sum(p[k][0] * p[(k + 1) % len(p)][1] - p[(k + 1) % len(p)][0] * p[k][1] for k in range(len(p)))
                        return p if s > 0 else list(reversed(p))

                    def clip_poly(subj, clip):
                        out = list(subj)
                        for k in range(len(clip)):
                            ca, cb = clip[k], clip[(k + 1) % len(clip)]
                            edge = (cb[0] - ca[0], cb[1] - ca[1])
                            inp = out
                            out = []
                            if not inp:
                                break
                            s = inp[-1]
                            for e in inp:
                                e_in = edge[0] * (e[1] - ca[1]) - edge[1] * (e[0] - ca[0]) >= 0
                                s_in = edge[0] * (s[1] - ca[1]) - edge[1] * (s[0] - ca[0]) >= 0
                                if e_in:
                                    if not s_in:
                                        dc = (ca[0] - cb[0], ca[1] - cb[1])
                                        dp = (s[0] - e[0], s[1] - e[1])
                                        den = dc[0] * dp[1] - dc[1] * dp[0]
                                        if abs(den) > 1e-12:
                                            n1 = ca[0] * cb[1] - ca[1] * cb[0]
                                            n2 = s[0] * e[1] - s[1] * e[0]
                                            out.append(((n1 * dp[0] - n2 * dc[0]) / den, (n1 * dp[1] - n2 * dc[1]) / den))
                                    out.append(e)
                                elif s_in:
                                    dc = (ca[0] - cb[0], ca[1] - cb[1])
                                    dp = (s[0] - e[0], s[1] - e[1])
                                    den = dc[0] * dp[1] - dc[1] * dp[0]
                                    if abs(den) > 1e-12:
                                        n1 = ca[0] * cb[1] - ca[1] * cb[0]
                                        n2 = s[0] * e[1] - s[1] * e[0]
                                        out.append(((n1 * dp[0] - n2 * dc[0]) / den, (n1 * dp[1] - n2 * dc[1]) / den))
                                s = e
                        return out

                    inter = clip_poly(ensure_ccw(proj((ti[3], ti[4], ti[5]))),
                                      ensure_ccw(proj((tj[3], tj[4], tj[5]))))
                    if len(inter) < 3:
                        continue
                    ov_area = 0.5 * abs(sum(inter[k][0] * inter[(k + 1) % len(inter)][1] -
                                            inter[(k + 1) % len(inter)][0] * inter[k][1]
                                            for k in range(len(inter))))
                    if ov_area < 1e-5:
                        continue
                    rec = (ti[0], tj[0], ti[2], tj[2], round(d_plane * 1000.0, 2), round(ov_area * 1e4, 2),
                           [round(ci.x, 2), round(ci.y, 2), round(ci.z, 2)])
                    if ti[0] != tj[0]:
                        diff_mesh.append(rec)
                    elif ti[2] != tj[2]:
                        cross_mat.append(rec)
                    else:
                        same_mat.append(rec)
        return diff_mesh, cross_mat, same_mat

    s4_d, s4_c, s4_s = run_sat(0.004)
    s6_d, s6_c, s6_s = run_sat(0.006)

    # Blocked glazing check (raycast inward/outward 0.14 m from every Glass pane face)
    opaque_verts, opaque_tris = [], []
    glass_panes = []
    for ob in meshes:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        mw = ob.matrix_world
        for f in bm.faces:
            m_name = ob.data.materials[f.material_index].name if f.material_index < len(ob.data.materials) else ""
            pts = [mw @ v.co for v in f.verts]
            nrm = (mw.to_3x3() @ f.normal).normalized()
            if "Glass" in m_name:
                if f.calc_area() > 0.08:
                    glass_panes.append((ob.name, m_name, sum(pts, Vector()) / len(pts), nrm))
            else:
                base = len(opaque_verts)
                opaque_verts.extend(pts)
                for k in range(1, len(pts) - 1):
                    opaque_tris.append((base, base + k, base + k + 1))
        bm.free()
    bvh_op = BVHTree.FromPolygons(opaque_verts, opaque_tris)
    blocked_glaze = []
    for obn, mn, cent, nrm in glass_panes:
        hit_pos = bvh_op.ray_cast(cent + nrm * 0.015, nrm, 0.10)[0] is not None
        hit_neg = bvh_op.ray_cast(cent - nrm * 0.015, -nrm, 0.10)[0] is not None
        if hit_pos and hit_neg:
            blocked_glaze.append((obn, mn, [round(cent.x, 2), round(cent.y, 2), round(cent.z, 2)]))

    report = {
        "asset_file": f"modular/buildings/{ASSET_ID}.blend",
        "asset_sha256": sha256_file(BLEND_PATH),
        "asset_bytes": os.path.getsize(BLEND_PATH),
        "scene_name": scene.name,
        "collections": [c.name for c in bpy.data.collections],
        "root_name": root.name,
        "bounds_local": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
        },
        "object_counts": {"total": len(col.objects), "meshes": len(meshes), "lights": len(lights)},
        "geometry": {
            "verts": sum(len(o.data.vertices) for o in meshes),
            "polys": sum(len(o.data.polygons) for o in meshes),
            "components": len(comp_list),
        },
        "gates": {
            "unparented_objects": len(unparented),
            "stray_cameras": len(stray_cams),
            "stray_curves_fonts": len(stray_cf),
            "visible_area_lights": len(vis_lights),
            "flat_2node_shaders": len(flat_mats),
            "object_coord_texbrick": len(obj_brick),
            "wave_wood_shaders": len(wave_wood),
            "frosted_clear_glass": len(frosted_clear_glass),
            "unpacked_images": len(unpacked_imgs),
            "tmp_image_paths": len(tmp_imgs),
            "packed_images": len(bpy.data.images),
            "min_z_below_zero": 1 if min(zs) < -1e-4 else 0,
            "non_manifold_edges": non_manifold_edges,
            "inverted_closed_shells": len(inverted_shells),
            "mirrored_sign_faces": len(mirrored_art),
            "sat_4mm": {"diff_mesh": len(s4_d), "cross_mat": len(s4_c), "same_mat": len(s4_s)},
            "sat_6mm": {"diff_mesh": len(s6_d), "cross_mat": len(s6_c), "same_mat": len(s6_s)},
            "bfs_floating_18mm": len(floating),
            "glass_faces_checked": len(glass_panes),
            "blocked_glazing": len(blocked_glaze),
        },
        "details": {
            "frosted_clear_glass": frosted_clear_glass,
            "inverted_shells": inverted_shells[:15],
            "mirrored_sign_faces": mirrored_art[:15],
            "sat_4mm_diff": s4_d[:15],
            "sat_4mm_cross": s4_c[:15],
            "sat_4mm_same": s4_s[:15],
            "sat_6mm_diff": s6_d[:15],
            "sat_6mm_cross": s6_c[:15],
            "sat_6mm_same": s6_s[:15],
            "bfs_floating_18mm": floating[:20],
            "blocked_glazing": blocked_glaze[:15],
        },
    }
    with open(os.path.join(OUT_DIR, "audit_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report["gates"], indent=2))
    if inverted_shells:
        print("INVERTED SAMPLE:", inverted_shells[:10])
    if mirrored_art:
        print("MIRRORED SAMPLE:", mirrored_art[:10])
    if floating:
        print("FLOATING SAMPLE:", floating[:10])
    if s6_d or s6_c or s6_s:
        print("SAT 6MM SAMPLE:", (s6_d[:5], s6_c[:5], s6_s[:5]))
    if frosted_clear_glass:
        print("FROSTED GLASS:", frosted_clear_glass)
    return report


# ==============================================================================
# 2. CYCLES METAL GPU RENDER SUITE (EXTERIOR + INTERIOR + CUTAWAYS + F01-F05 PROBES)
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


def set_world(mode="daylight", sun_az=math.radians(215), sun_el=math.radians(38)):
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
        bg.inputs["Strength"].default_value = 0.13
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    elif mode == "dusk":
        sky = nt.nodes.new("ShaderNodeTexSky")
        sky.sky_type = "MULTIPLE_SCATTERING"
        sky.sun_disc = False
        sky.sun_elevation = math.radians(2.5)
        sky.sun_rotation = sun_az
        bg.inputs["Strength"].default_value = 0.055
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    else:  # cutaway dark studio
        bg.inputs["Color"].default_value = (0.015, 0.020, 0.028, 1.0)
        bg.inputs["Strength"].default_value = 1.0
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.world = w


def add_ground_plane():
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=220.0)
    me = bpy.data.meshes.new("TempGround")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("TempGroundMat")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.28, 0.29, 0.27, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.90
    me.materials.append(m)
    ob = bpy.data.objects.new("TempGround", me)
    ob.location = (0.0, 0.0, -0.008)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def render_cam(cam_obj, loc, target, out_path, lens=28.0, ortho=False, ortho_scale=130.0, roll_90=False):
    cam_obj.location = loc
    d = target - loc
    q = d.to_track_quat("-Z", "Y")
    if roll_90:
        from mathutils import Quaternion
        q = q @ Quaternion((0.0, 0.0, 1.0), math.radians(-90.0))
    cam_obj.rotation_euler = q.to_euler()
    cam_obj.data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.1
    cam_obj.data.clip_end = 600.0
    bpy.context.scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered: {out_path}")


def run_renders(report, only_set=None):
    os.makedirs(EXT_DIR, exist_ok=True)
    os.makedirs(INT_DIR, exist_ok=True)
    setup_cycles(samples=48, res_x=1280, res_y=800)

    cam_d = bpy.data.cameras.new("TempCam")
    cam = bpy.data.objects.new("TempCam", cam_d)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    gnd = add_ground_plane()

    # 11 EXTERIOR VIEWS (9 full campus/elevation/roof views + 2 targeted F04/F05 closeup probes!)
    ext_specs = [
        ("ext_01_sw_hero_s01.png", uvz(-44.0, -90.0, 5.0), uvz(-2.0, -22.0, 12.0), 25.0, "daylight", 225, 36, False, 0, False),
        ("ext_02_nw_core_grant_s02.png", uvz(-56.0, +94.0, 7.5), uvz(-4.0, +24.0, 13.5), 25.0, "daylight", 135, 38, False, 0, False),
        ("ext_03_nw_dusk_glow_s03.png", uvz(-56.0, +94.0, 7.0), uvz(-6.0, +20.0, 13.0), 25.0, "dusk", 135, 4, False, 0, False),
        ("ext_04_west_elevation_g06_step.png", uvz(-104.0, 0.0, 12.0), uvz(-17.0, 0.0, 12.0), 30.0, "daylight", 240, 36, False, 0, False),
        ("ext_05_east_elevation_g09_step.png", uvz(+104.0, 0.0, 12.0), uvz(+17.0, 0.0, 12.0), 30.0, "daylight", 65, 38, False, 0, False),
        ("ext_06_south_portals_wood_st.png", uvz(+2.0, -100.0, 7.5), uvz(+1.0, -57.5, 10.5), 28.0, "daylight", 195, 36, False, 0, False),
        ("ext_07_north_core_rawls.png", uvz(-2.0, +104.0, 8.5), uvz(-2.0, +57.5, 13.5), 26.0, "daylight", 35, 42, False, 0, False),
        ("ext_08_aerial_sw_iso.png", uvz(-76.0, -86.0, 62.0), uvz(0.0, 0.0, 11.0), 30.0, "daylight", 215, 42, False, 0, False),
        ("ext_09_roof_deck8_plan_s10.png", uvz(0.0, 0.0, 95.0), uvz(0.0, 0.0, 19.0), 35.0, "daylight", 195, 52, True, 132.0, True),
        # Probe-matching F04 & F05 exterior closeups:
        ("ext_10_sw_t3_clear_door_jamb_fixed.png", uvz(-22.5, -67.5, 2.2), uvz(-15.2, -59.5, 2.0), 28.0, "daylight", 220, 36, False, 0, False),
        ("ext_11_se_exit_booth_interior_fixed.png", uvz(+9.5, -64.5, 1.8), uvz(+13.2, -55.2, 1.6), 28.0, "daylight", 190, 38, False, 0, False),
    ]
    ext_files = []
    for fname, loc, tgt, lens, wmode, az, el, is_ortho, oscale, r90 in ext_specs:
        ext_files.append(fname)
        if only_set and fname not in only_set:
            continue
        set_world(wmode, math.radians(az), math.radians(el))
        render_cam(cam, loc, tgt, os.path.join(EXT_DIR, fname), lens=lens, ortho=is_ortho, ortho_scale=oscale, roll_90=r90)

    # 12 INTERIOR VIEWS (9 primary views + 3 targeted F01/F03/F05 closeup probes!)
    set_world("daylight", math.radians(215), math.radians(40))
    int_specs = [
        ("int_01_south_enter_portal_gates.png", uvz(-7.8, -64.5, 1.85), uvz(-7.8, -51.0, 1.85), 24.0),
        ("int_02_south_exit_portal_booth.png", uvz(+11.8, -66.5, 2.0), uvz(+11.2, -55.0, 1.8), 24.0),
        ("int_03_west_w01_grant_portal.png", uvz(-24.0, +53.6, 1.9), uvz(-12.0, +53.6, 1.8), 24.0),
        ("int_04_deck3_west_clearspan_aisle.png", uvz(-8.8, -32.0, 6.2), uvz(-7.2, -8.0, 6.6), 22.0),
        ("int_05_deck4_crown_crossover.png", uvz(-11.5, -2.5, 10.4), uvz(+8.0, +1.5, 10.1), 22.0),
        ("int_06_t2_nw_elevator_lobby.png", uvz(-14.75, +54.2, 5.55), uvz(-14.75, +58.6, 5.45), 24.0),
        ("int_07_t3_sw_glazed_stairwell.png", uvz(-15.5, -56.0, 5.6), uvz(-15.4, -59.5, 5.2), 20.0),
        ("int_08_t1_midwest_glazed_stairwell.png", uvz(-16.0, +0.4, 7.1), uvz(-19.5, +0.4, 6.8), 20.0),
        ("int_09_deck8_roof_bollards_poles_s06.png", uvz(-6.5, -18.0, 22.4), uvz(+2.0, +24.0, 21.6), 26.0),
        # Probe-matching F01, F05 & F03 interior closeups:
        ("int_10_t1_stair_rails_standpipe_fixed.png", uvz(-19.5, -0.8, 5.9), uvz(-18.0, +2.5, 6.2), 20.0),
        ("int_11_t2_elevator_call_lanterns_fixed.png", uvz(-14.75, +55.6, 5.25), uvz(-14.75, +58.4, 5.50), 26.0),
        ("int_12_w01_ada_guardrail_fixed.png", uvz(-12.5, +50.5, 2.0), uvz(-14.5, +43.5, 1.3), 24.0),
    ]
    int_files = []
    for fname, loc, tgt, lens in int_specs:
        int_files.append(fname)
        if only_set and fname not in only_set:
            continue
        render_cam(cam, loc, tgt, os.path.join(INT_DIR, fname), lens=lens)

    # 2 UNCROPPED HORIZONTAL CUTAWAY PLANS (Ground Level 1 & Typical Mid Deck 4)
    set_world("cutaway")
    gnd.hide_render = True
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    orig_meshes = [o for o in col.objects if o.type == "MESH"]
    lt_d = bpy.data.lights.new("CutFill", type="SUN")
    lt_d.energy = 2.6
    lt_o = bpy.data.objects.new("CutFill", lt_d)
    lt_o.rotation_euler = (math.radians(18), math.radians(12), 0.0)
    bpy.context.scene.collection.objects.link(lt_o)

    for cname, z_cut in [("int_cut_01_ground_level.png", 3.10), ("int_cut_02_mid_deck4.png", 11.80)]:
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
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0),
                                   clear_outer=True, clear_inner=False)
            me = bpy.data.meshes.new(f"Cut_{ob.name}")
            bm.to_mesh(me)
            bm.free()
            for mat in ob.data.materials:
                me.materials.append(mat)
            co = bpy.data.objects.new(f"Cut_{ob.name}", me)
            bpy.context.scene.collection.objects.link(co)
            temp_objs.append(co)
        render_cam(cam, uvz(0.0, 0.0, z_cut + 75.0), uvz(0.0, 0.0, z_cut - 2.0),
                   os.path.join(INT_DIR, cname), ortho=True, ortho_scale=132.0, roll_90=True)
        for co in temp_objs:
            bpy.data.objects.remove(co, do_unlink=True)
        for ob in orig_meshes:
            ob.hide_render = False

    meta = {
        "building_id": ASSET_ID,
        "registry_id": "R144",
        "revision": "revision_r02",
        "asset_file": report["asset_file"],
        "asset_sha256": report["asset_sha256"],
        "asset_bytes": report["asset_bytes"],
        "bounds_local": report["bounds_local"],
        "object_counts": report["object_counts"],
        "geometry": report["geometry"],
        "gates": report["gates"],
        "renders_exterior": ext_files,
        "renders_interior": int_files,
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
