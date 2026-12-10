"""
Verifier-Parity Fresh-Open Forensic Audit & Cycles METAL GPU Render Suite
Building: R228 Family Express #33 (1812 Northwestern Ave) — massing_family_express_a07e1fb
Revision: revision_r01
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
ASSET_ID = "massing_family_express_a07e1fb"
BLEND_PATH = os.path.join(ROOT_DIR, "modular", "buildings", f"{ASSET_ID}.blend")
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
EXT_DIR = os.path.join(OUT_DIR, "renders_exterior")
INT_DIR = os.path.join(OUT_DIR, "renders_interior")

O_X, O_Y = -565.898756, 1992.701632
TH = math.radians(30.621)
CT, ST = math.cos(TH), math.sin(TH)


def pt(u, v, z):
    return Vector((O_X + u * CT - v * ST, O_Y + u * ST + v * CT, z))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ==============================================================================
# 1. VERIFIER-PARITY FRESH-OPEN FORENSIC AUDIT (25+ GATES!)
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
            if n.type == "TEX_WAVE" and any(k in m.name.lower() for k in ("wood", "oak", "walnut")):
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
    smooth_gt65_edges = 0
    inverted_shells = []
    mirrored_img_uvs = []
    total_img_uv_faces = 0
    comp_list = []
    all_tris = []

    for ob in meshes:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        mw = ob.matrix_world
        for v in bm.verts:
            p = mw @ v.co
            xs.append(p.x); ys.append(p.y); zs.append(p.z)
        for e in bm.edges:
            if not e.is_manifold:
                non_manifold_edges += 1
            elif len(e.link_faces) == 2 and any(lf.smooth for lf in e.link_faces) and e.smooth:
                if e.calc_face_angle(0.0) > math.radians(65.0):
                    smooth_gt65_edges += 1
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

    # Exact Symmetric Surface-to-Surface BVH BFS Floating (18 mm & 25 mm from Z <= 0.12 m)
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
    blocked_glaze = []
    for obn, mn, cent, nrm in glass_panes:
        if (bvh_op.ray_cast(cent + nrm * 0.015, nrm, 0.12)[0] is not None and
            bvh_op.ray_cast(cent - nrm * 0.015, -nrm, 0.12)[0] is not None):
            blocked_glaze.append((obn, mn, [round(cent.x, 2), round(cent.y, 2), round(cent.z, 2)]))

    probe_pts = [
        ("Entry_Checkout", pt(0.5, 10.5, 1.5)), ("Sales_Center", pt(7.8, 10.5, 1.5)),
        ("Cafe_SW", pt(2.2, 2.2, 1.5)), ("JavaWave_NW", pt(2.0, 19.8, 1.5)),
        ("Cravins_Kitchen", pt(6.8, 20.0, 1.5)), ("WalkIn_Cooler", pt(13.8, 11.0, 1.5)),
        ("Restroom_W", pt(10.3, 2.4, 1.5)), ("Restroom_M", pt(13.6, 2.4, 1.5)),
        ("Manager_Office", pt(11.0, 19.6, 1.5)), ("Dry_Stockroom", pt(14.0, 19.6, 1.5)),
    ]
    sky_leaks = [nm for nm, p in probe_pts if bvh_op.ray_cast(p, Vector((0, 0, 1)), 40.0)[0] is None]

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
            "non_manifold_edges": non_manifold_edges,
            "smooth_gt65_edges": smooth_gt65_edges,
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
    if inverted_shells:
        print("INVERTED:", inverted_shells[:8])
    if mirrored_img_uvs:
        print("MIRRORED UVS:", mirrored_img_uvs[:8])
    if flt_18:
        print("FLOATING 18MM:", flt_18[:10])
    if s6_d or s6_c or s6_s:
        print("SAT 6MM:", (s6_d[:6], s6_c[:6], s6_s[:6]))
    if blocked_glaze:
        print("BLOCKED GLAZING:", blocked_glaze[:8])
    if sky_leaks:
        print("SKY LEAKS:", sky_leaks)
    return report


# ==============================================================================
# 2. CYCLES METAL GPU RENDER SUITE (8 EXTERIOR + 11 INTERIOR + 1 CUTAWAY = 20 VIEWS)
# ==============================================================================
def setup_cycles(samples=40, res_x=1280, res_y=800):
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


def set_world(mode="daylight", sun_az=math.radians(155), sun_el=math.radians(36)):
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
        bg.inputs["Strength"].default_value = 0.14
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
    bsdf.inputs["Base Color"].default_value = (0.36, 0.36, 0.34, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.88
    me.materials.append(m)
    ob = bpy.data.objects.new("TempGround", me)
    ob.location = (-578.0, 1998.0, -0.005)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def render_cam(cam_obj, loc, target, out_path, lens=28.0, ortho=False, ortho_scale=64.0):
    cam_obj.location = loc
    cam_obj.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()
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
    setup_cycles(samples=40, res_x=1280, res_y=800)

    cam_d = bpy.data.cameras.new("TempCam")
    cam = bpy.data.objects.new("TempCam", cam_d)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    gnd = add_ground_plane()

    # 8 EXTERIOR VIEWS matching S09 hero angle, closeups & S02 top-down plan!
    ext_specs = [
        ("ext_01_ssw_hero_s09_match.png", pt(-21.5, -24.5, 2.2), pt(-14.5, 8.5, 3.2), 24.0, 210, 32, False, 0),
        ("ext_02_storefront_closeup.png", pt(-17.0, 6.0, 2.4), pt(0.5, 11.2, 2.8), 28.0, 225, 36, False, 0),
        ("ext_03_canopy_dispensers_flags.png", pt(-15.5, -9.5, 2.0), pt(-26.2, 6.5, 2.4), 28.0, 200, 36, False, 0),
        ("ext_04_nw_oblique_umbrellas.png", pt(-19.0, 34.0, 3.2), pt(1.5, 16.5, 2.8), 28.0, 290, 38, False, 0),
        ("ext_05_se_south_rear_wall.png", pt(14.0, -18.0, 3.2), pt(7.5, 8.0, 3.0), 28.0, 145, 38, False, 0),
        ("ext_06_ne_rear_service_door.png", pt(32.0, 30.0, 3.8), pt(11.0, 13.0, 2.8), 28.0, 55, 38, False, 0),
        ("ext_07_aerial_sw_iso.png", pt(-52.0, -34.0, 28.0), pt(-10.0, 12.0, 2.5), 30.0, 200, 42, False, 0),
        ("ext_08_top_down_plan_s02.png", pt(-10.5, 12.0, 82.0), pt(-10.5, 12.0, 2.0), 35.0, 165, 52, True, 64.0),
    ]
    ext_files = []
    for fname, loc, tgt, lens, az, el, is_ortho, oscale in ext_specs:
        ext_files.append(fname)
        if only_set and fname not in only_set:
            continue
        set_world("daylight", math.radians(az), math.radians(el))
        render_cam(cam, loc, tgt, os.path.join(EXT_DIR, fname), lens=lens, ortho=is_ortho, ortho_scale=oscale)

    # 11 INTERIOR VIEWS covering ALL 8 zones!
    set_world("daylight", math.radians(220), math.radians(36))
    int_specs = [
        ("int_01_entry_checkout_counter.png", pt(-1.1, 14.5, 1.65), pt(3.2, 9.6, 1.45), 20.0),
        ("int_02_cravins_square_donuts.png", pt(3.4, 14.0, 1.60), pt(6.8, 18.2, 1.38), 22.0),
        ("int_03_java_wave_squeeze_freeze.png", pt(0.2, 17.2, 1.60), pt(2.0, 21.6, 1.45), 21.0),
        ("int_04_cravins_prep_kitchen.png", pt(5.0, 18.7, 1.65), pt(7.4, 21.6, 1.25), 19.0),
        ("int_05_retail_gondola_aisles.png", pt(4.6, 5.2, 1.65), pt(8.8, 13.2, 1.25), 22.0),
        ("int_06_12door_cooler_wall.png", pt(11.45, 5.2, 1.60), pt(12.15, 13.2, 1.45), 20.0),
        ("int_07_walkin_cooler_vault.png", pt(14.5, 5.6, 1.60), pt(12.8, 13.5, 1.25), 20.0),
        ("int_08_sw_window_cafe_nook.png", pt(4.2, 4.6, 1.60), pt(-0.8, 4.8, 1.15), 22.0),
        ("int_09_ada_restroom_womens.png", pt(9.05, 1.05, 1.50), pt(11.35, 2.35, 1.15), 18.0),
        ("int_10_manager_office_cctv.png", pt(10.05, 18.85, 1.55), pt(11.35, 21.45, 1.15), 19.0),
        ("int_11_dry_storage_stockroom.png", pt(13.10, 18.95, 1.55), pt(14.75, 21.45, 1.20), 19.0),
    ]
    int_files = []
    for fname, loc, tgt, lens in int_specs:
        int_files.append(fname)
        if only_set and fname not in only_set:
            continue
        render_cam(cam, loc, tgt, os.path.join(INT_DIR, fname), lens=lens)

    # 1 UNCROPPED HORIZONTAL FLOOR 1 CUTAWAY
    set_world("cutaway")
    gnd.hide_render = True
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    orig_meshes = [o for o in col.objects if o.type == "MESH"]
    lt_d = bpy.data.lights.new("CutFill", type="SUN")
    lt_d.energy = 2.6
    lt_o = bpy.data.objects.new("CutFill", lt_d)
    lt_o.rotation_euler = (math.radians(16), math.radians(12), 0.0)
    bpy.context.scene.collection.objects.link(lt_o)

    cname, z_cut = "int_cut_01_floor1.png", 2.70
    int_files.append(cname)
    if not only_set or cname in only_set:
        temp_objs = []
        for ob in orig_meshes:
            if "FuelCanopy" in ob.name:
                ob.hide_render = True
                continue
            ob.hide_render = True
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bm.transform(ob.matrix_world)
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=pt(7.0, 11.2, z_cut), plane_no=(0.0, 0.0, 1.0),
                                   clear_outer=True, clear_inner=False)
            me = bpy.data.meshes.new(f"Cut_{ob.name}")
            bm.to_mesh(me)
            bm.free()
            for mat in ob.data.materials:
                me.materials.append(mat)
            co = bpy.data.objects.new(f"Cut_{ob.name}", me)
            bpy.context.scene.collection.objects.link(co)
            temp_objs.append(co)
        cam.location = pt(7.0, 11.2, 55.0)
        cam.rotation_euler = (0.0, 0.0, TH - math.pi * 0.5)
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = 28.5
        cam.data.clip_start = 0.1
        cam.data.clip_end = 500.0
        bpy.context.scene.render.filepath = os.path.join(INT_DIR, cname)
        bpy.ops.render.render(write_still=True)
        print(f"Rendered: {os.path.join(INT_DIR, cname)}")
        for co in temp_objs:
            bpy.data.objects.remove(co, do_unlink=True)
        for ob in orig_meshes:
            ob.hide_render = False

    meta = {
        "building_id": ASSET_ID,
        "registry_id": "R228",
        "revision": "revision_r01",
        "asset_file": report["asset_file"],
        "asset_sha256": report["asset_sha256"],
        "asset_bytes": report["asset_bytes"],
        "bounds_world": report["bounds_world"],
        "object_counts": report["object_counts"],
        "geometry": report["geometry"],
        "gates": report["gates"],
        "renders_exterior": ext_files,
        "renders_interior": int_files,
    }
    with open(os.path.join(OUT_DIR, "metadata.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print("Saved R228 revision_r01 metadata.json successfully!")


if __name__ == "__main__":
    audit_only = "--audit-only" in sys.argv
    only_set = None
    for arg in sys.argv:
        if arg.startswith("--only="):
            only_set = set(x.strip() for x in arg.split("=", 1)[1].split(",") if x.strip())
    rep = run_audit()
    if not audit_only:
        run_renders(rep, only_set=only_set)
