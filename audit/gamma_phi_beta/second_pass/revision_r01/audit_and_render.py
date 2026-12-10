"""Fresh-open Blender 5.3 verifier-parity technical audit + Cycles METAL GPU render suite for R212 Gamma Phi Beta revision_r01.

Usage:
  /opt/homebrew/bin/blender -b modular/buildings/gamma_phi_beta.blend --python audit/gamma_phi_beta/second_pass/revision_r01/audit_and_render.py -- --audit-only
  /opt/homebrew/bin/blender -b modular/buildings/gamma_phi_beta.blend --python audit/gamma_phi_beta/second_pass/revision_r01/audit_and_render.py
"""
import hashlib
import json
import math
import os
import sys
from collections import defaultdict
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REV_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(REV_DIR))))
BLEND_PATH = os.path.join(ROOT_DIR, "modular", "buildings", "gamma_phi_beta.blend")
EXT_DIR = os.path.join(REV_DIR, "renders_exterior")
INT_DIR = os.path.join(REV_DIR, "renders_interior")

THETA_U = math.radians(24.4188)
UX, UY = math.cos(THETA_U), math.sin(THETA_U)
VX, VY = -math.sin(THETA_U), math.cos(THETA_U)


def uvz(u, v, z):
    return Vector((u * UX + v * VX, u * UY + v * VY, z))


def to_uvz(p):
    return (p.x * UX + p.y * UY, p.x * VX + p.y * VY, p.z)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ==============================================================================
# 1. STRICT VERIFIER-PARITY AUDIT
# ==============================================================================
def run_audit():
    scene = bpy.context.scene
    cols = list(scene.collection.children)
    col = bpy.data.collections.get("Asset_gamma_phi_beta")
    root = bpy.data.objects.get("AssetRoot_gamma_phi_beta")

    objs = list(col.objects) if col else []
    mesh_objs = [o for o in objs if o.type == "MESH"]
    light_objs = [o for o in objs if o.type == "LIGHT"]

    # Contract & hygiene checks
    massing_leaks = []
    for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.collections, bpy.data.scenes, bpy.data.images):
        for db in coll:
            if "massing" in db.name.lower():
                massing_leaks.append(db.name)

    unparented = [o.name for o in objs if o != root and o.parent != root]
    stray_cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    stray_curves_fonts = [o.name for o in bpy.data.objects if o.type in ("CURVE", "FONT")]
    visible_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy or o.visible_transmission]

    # Material & image checks
    flat_shaders = []
    for m in bpy.data.materials:
        n_cnt = len(m.node_tree.nodes) if m.node_tree else 0
        if n_cnt <= 2:
            flat_shaders.append((m.name, n_cnt))
    unpacked_images = [im.name for im in bpy.data.images if im.packed_file is None]

    # Bounds & geometry extraction
    bmin = Vector((1e9, 1e9, 1e9))
    bmax = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_polys = 0

    inverted_shells = []
    non_manifold_edges = 0
    mirrored_art_faces = []
    all_components = []  # (obj_name, comp_id, verts_world, tris_world, mat_names)
    tri_records = []     # for strict plane-bucketed SAT

    for ob in mesh_objs:
        mw = ob.matrix_world
        me = ob.data
        total_verts += len(me.vertices)
        total_polys += len(me.polygons)
        for v in me.vertices:
            pw = mw @ v.co
            bmin.x, bmin.y, bmin.z = min(bmin.x, pw.x), min(bmin.y, pw.y), min(bmin.z, pw.z)
            bmax.x, bmax.y, bmax.z = max(bmax.x, pw.x), max(bmax.y, pw.y), max(bmax.z, pw.z)

        bm = bmesh.new()
        bm.from_mesh(me)
        bm.transform(mw)
        bm.verts.index_update()
        bm.edges.index_update()
        bm.faces.index_update()
        bm.normal_update()

        uv_lay = bm.loops.layers.uv.active
        non_manifold_edges += sum(1 for e in bm.edges if not e.is_manifold)

        # Check right-reading UVs on all image-textured faces
        if uv_lay:
            for f in bm.faces:
                mname = me.materials[f.material_index].name if f.material_index < len(me.materials) else ""
                if mname.startswith("Mat_Img_") and len(f.loops) >= 3:
                    l0, l1, l2 = f.loops[0], f.loops[1], f.loops[2]
                    p0, p1, p2 = l0.vert.co, l1.vert.co, l2.vert.co
                    uv0, uv1, uv2 = l0[uv_lay].uv, l1[uv_lay].uv, l2[uv_lay].uv
                    du1, dv1 = uv1.x - uv0.x, uv1.y - uv0.y
                    du2, dv2 = uv2.x - uv0.x, uv2.y - uv0.y
                    det = du1 * dv2 - du2 * dv1
                    if det <= 0.0:
                        mirrored_art_faces.append((ob.name, mname, to_uvz(f.calc_center_median())))

        # Connected components & signed volume check
        visited = set()
        comp_idx = 0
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
            is_closed = all(len(e.link_faces) == 2 for fc in comp for e in fc.edges)
            if is_closed:
                c0 = comp[0].verts[0].co
                vol = 0.0
                for fc in comp:
                    v0 = fc.verts[0].co - c0
                    for k in range(1, len(fc.verts) - 1):
                        vol += v0.dot((fc.verts[k].co - c0).cross(fc.verts[k + 1].co - c0))
                if vol < -1e-9:
                    c_pt = sum((fc.calc_center_median() for fc in comp), Vector()) / len(comp)
                    inverted_shells.append((ob.name, comp_idx, round(vol / 6.0, 6), [round(x, 3) for x in to_uvz(c_pt)]))

            # Collect component verts & tris for floating check + SAT
            c_verts = list({v.index: v.co.copy() for fc in comp for v in fc.verts}.values())
            c_tris = []
            c_mats = set()
            for fc in comp:
                mname = me.materials[fc.material_index].name if fc.material_index < len(me.materials) else ""
                c_mats.add(mname)
                n = fc.normal.normalized()
                vs = [v.co.copy() for v in fc.verts]
                for k in range(1, len(vs) - 1):
                    t0, t1, t2 = vs[0], vs[k], vs[k + 1]
                    area = 0.5 * (t1 - t0).cross(t2 - t0).length
                    c_tris.append((t0, t1, t2))
                    if area >= 1e-5:  # >= 0.1 cm^2
                        tri_records.append((ob.name, comp_idx, mname, t0, t1, t2, n, area))
            all_components.append((ob.name, comp_idx, c_verts, c_tris, sorted(c_mats)))
            comp_idx += 1
        bm.free()

    # --- Strict Plane-Bucketed Shrunk-BVH SAT (dot >= 0.994, 4 mm & 6 mm) ---
    # Precompute 3D AABB per tri for O(1) fast rejection inside each plane bucket!
    def check_sat(tol_m):
        buckets = defaultdict(list)
        for rec in tri_records:
            obn, cid, mname, t0, t1, t2, n, area = rec
            cen = (t0 + t1 + t2) / 3.0
            s = 0.992
            p0 = cen + (t0 - cen) * s
            p1 = cen + (t1 - cen) * s
            p2 = cen + (t2 - cen) * s
            d = n.dot(cen)
            bb = (min(p0.x, p1.x, p2.x), max(p0.x, p1.x, p2.x),
                  min(p0.y, p1.y, p2.y), max(p0.y, p1.y, p2.y),
                  min(p0.z, p1.z, p2.z), max(p0.z, p1.z, p2.z))
            qnx, qny, qnz = int(round(n.x * 20)), int(round(n.y * 20)), int(round(n.z * 20))
            qd = int(round(d / (tol_m * 1.5)))
            item = (obn, cid, mname, p0, p1, p2, n, d, bb)
            for dd in (-1, 0, 1):
                buckets[(qnx, qny, qnz, qd + dd)].append(item)

        diff_mesh = []
        cross_mat = []
        same_mat = []
        seen_pairs = set()

        def tri_overlap_2d(a0, a1, a2, b0, b1, b2, n):
            ref = Vector((1, 0, 0)) if abs(n.x) < 0.8 else Vector((0, 1, 0))
            e1 = n.cross(ref).normalized()
            e2 = n.cross(e1).normalized()
            pa = [(p.dot(e1), p.dot(e2)) for p in (a0, a1, a2)]
            pb = [(p.dot(e1), p.dot(e2)) for p in (b0, b1, b2)]
            if (max(x for x, _ in pa) <= min(x for x, _ in pb) or
                max(x for x, _ in pb) <= min(x for x, _ in pa) or
                max(y for _, y in pa) <= min(y for _, y in pb) or
                max(y for _, y in pb) <= min(y for _, y in pa)):
                return False
            for poly1, poly2 in [(pa, pb), (pb, pa)]:
                for i in range(3):
                    x1, y1 = poly1[i]
                    x2, y2 = poly1[(i + 1) % 3]
                    ax, ay = -(y2 - y1), (x2 - x1)
                    if abs(ax) < 1e-12 and abs(ay) < 1e-12:
                        continue
                    p1_ = [x * ax + y * ay for x, y in poly1]
                    p2_ = [x * ax + y * ay for x, y in poly2]
                    if max(p1_) <= min(p2_) + 1e-7 or max(p2_) <= min(p1_) + 1e-7:
                        return False
            return True

        for key, items in buckets.items():
            if len(items) < 2:
                continue
            # Sort by bb[0] (min_x) for sweep-and-prune O(N log N) inside large Z-buckets!
            items.sort(key=lambda it: it[8][0])
            n_it = len(items)
            for i in range(n_it):
                ob1, c1, m1, a0, a1, a2, n1, d1, bb1 = items[i]
                ax1 = bb1[1] + tol_m
                for j in range(i + 1, n_it):
                    ob2, c2, m2, b0, b1, b2, n2, d2, bb2 = items[j]
                    if bb2[0] > ax1:
                        break
                    if (bb1[3] + tol_m < bb2[2] or bb2[3] + tol_m < bb1[2] or
                        bb1[5] + tol_m < bb2[4] or bb2[5] + tol_m < bb1[4]):
                        continue
                    if ob1 == ob2 and c1 == c2:
                        continue
                    if n1.dot(n2) < 0.994 or abs(d1 - d2) > tol_m:
                        continue
                    pair_key = (ob1, c1, m1, ob2, c2, m2) if (ob1, c1, m1) <= (ob2, c2, m2) else (ob2, c2, m2, ob1, c1, m1)
                    if pair_key in seen_pairs:
                        continue
                    if tri_overlap_2d(a0, a1, a2, b0, b1, b2, n1):
                        seen_pairs.add(pair_key)
                        cen = (a0 + a1 + a2 + b0 + b1 + b2) / 6.0
                        info = {
                            "a": f"{ob1}[{c1}]:{m1}",
                            "b": f"{ob2}[{c2}]:{m2}",
                            "gap_mm": round(abs(d1 - d2) * 1000.0, 2),
                            "uvz": [round(x, 3) for x in to_uvz(cen)],
                        }
                        if ob1 != ob2:
                            diff_mesh.append(info)
                        elif m1 != m2:
                            cross_mat.append(info)
                        else:
                            same_mat.append(info)
        return diff_mesh, cross_mat, same_mat

    sat4 = check_sat(0.004)
    sat6 = check_sat(0.006)

    # --- Symmetric Surface-to-Surface Floating Component Check (18 mm & 25 mm) ---
    # Sweep-and-prune on component X-AABB for ~10x speedup!
    comp_aabbs = []
    comp_bvhs = []
    for obn, cid, verts, tris, cmats in all_components:
        xs = [v.x for v in verts]
        ys = [v.y for v in verts]
        zs = [v.z for v in verts]
        comp_aabbs.append((min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
        vlist = []
        plist = []
        for t0, t1, t2 in tris:
            i0 = len(vlist)
            vlist.extend([t0, t1, t2])
            plist.append((i0, i0 + 1, i0 + 2))
        comp_bvhs.append(BVHTree.FromPolygons(vlist, plist))

    # Build 2 m grid spatial index for components
    grid = defaultdict(list)
    for idx_c, (x0, x1, y0, y1, z0, z1) in enumerate(comp_aabbs):
        for gx in range(int(math.floor((x0 - 0.04) / 2.0)), int(math.floor((x1 + 0.04) / 2.0)) + 1):
            for gy in range(int(math.floor((y0 - 0.04) / 2.0)), int(math.floor((y1 + 0.04) / 2.0)) + 1):
                for gz in range(int(math.floor((z0 - 0.04) / 2.0)), int(math.floor((z1 + 0.04) / 2.0)) + 1):
                    grid[(gx, gy, gz)].append(idx_c)

    floating_18 = []
    floating_25 = []
    n_comp = len(all_components)
    for i in range(n_comp):
        obn, cid, verts, tris, cmats = all_components[i]
        ax0, ax1, ay0, ay1, az0, az1 = comp_aabbs[i]
        if az0 <= 0.018:
            continue
        best_d = az0
        bvh_i = comp_bvhs[i]
        cand = set()
        for gx in range(int(math.floor((ax0 - 0.04) / 2.0)), int(math.floor((ax1 + 0.04) / 2.0)) + 1):
            for gy in range(int(math.floor((ay0 - 0.04) / 2.0)), int(math.floor((ay1 + 0.04) / 2.0)) + 1):
                for gz in range(int(math.floor((az0 - 0.04) / 2.0)), int(math.floor((az1 + 0.04) / 2.0)) + 1):
                    cand.update(grid[(gx, gy, gz)])
        cand.discard(i)
        for j in cand:
            bx0, bx1, by0, by1, bz0, bz1 = comp_aabbs[j]
            if (ax1 + 0.030 < bx0 or bx1 + 0.030 < ax0 or
                ay1 + 0.030 < by0 or by1 + 0.030 < ay0 or
                az1 + 0.030 < bz0 or bz1 + 0.030 < az0):
                continue
            if bvh_i.overlap(comp_bvhs[j]):
                best_d = 0.0
                break
            bvh_j = comp_bvhs[j]
            for v in verts:
                _, _, _, d = bvh_j.find_nearest(v, best_d)
                if d is not None and d < best_d:
                    best_d = d
                    if best_d <= 0.017:
                        break
            if best_d <= 0.017:
                break
            for v in all_components[j][2]:
                _, _, _, d = bvh_i.find_nearest(v, best_d)
                if d is not None and d < best_d:
                    best_d = d
                    if best_d <= 0.017:
                        break
            if best_d <= 0.017:
                break
        if best_d > 0.018:
            cen = sum(verts, Vector()) / len(verts)
            rec = {"obj": obn, "comp": cid, "mats": cmats, "gap_mm": round(best_d * 1000.0, 1),
                   "uvz": [round(x, 3) for x in to_uvz(cen)]}
            floating_18.append(rec)
            if best_d > 0.025:
                floating_25.append(rec)

    # --- Blocked Exterior Glazing Raycast Check (0.85 m inward clearance) ---
    # Build single BVH of all non-glass, non-window-frame solid meshes (walls, furniture, trim)
    solid_v = []
    solid_p = []
    for ob in mesh_objs:
        if ob.name == "GPB_Ext_Windows":
            continue
        mw = ob.matrix_world
        me = ob.data
        base = len(solid_v)
        solid_v.extend([mw @ v.co for v in me.vertices])
        for p in me.polygons:
            mname = me.materials[p.material_index].name if p.material_index < len(me.materials) else ""
            if "Glass" in mname or "Levolor" in mname:
                continue
            vs = p.vertices
            for k in range(1, len(vs) - 1):
                solid_p.append((base + vs[0], base + vs[k], base + vs[k + 1]))
    solid_bvh = BVHTree.FromPolygons(solid_v, solid_p)

    blocked_glazing = []
    glass_panes_checked = 0
    win_ob = bpy.data.objects.get("GPB_Ext_Windows")
    if win_ob:
        mw = win_ob.matrix_world
        me = win_ob.data
        # Group glass faces by approximate pane center
        seen_panes = set()
        for p in me.polygons:
            mname = me.materials[p.material_index].name if p.material_index < len(me.materials) else ""
            if mname != "Mat_Glass_Arch":
                continue
            if p.area < 0.05:
                continue
            cen = mw @ p.center
            n = (mw.to_3x3() @ p.normal).normalized()
            # Only test inward-pointing glass faces (pointing toward building center (0,0))
            to_center = Vector((-cen.x, -cen.y, 0.0))
            if n.dot(to_center) <= 0.1:
                continue
            key = (round(cen.x, 1), round(cen.y, 1), round(cen.z, 1))
            if key in seen_panes:
                continue
            seen_panes.add(key)
            glass_panes_checked += 1
            hit, hn, hi, dist = solid_bvh.ray_cast(cen + n * 0.12, n, 0.65)
            if hit is not None:
                blocked_glazing.append({"uvz": [round(x, 3) for x in to_uvz(cen)], "dist_m": round(dist + 0.12, 3)})

    report = {
        "asset_file": "modular/buildings/gamma_phi_beta.blend",
        "asset_sha256": sha256_file(BLEND_PATH),
        "asset_bytes": os.path.getsize(BLEND_PATH),
        "scene_name": scene.name,
        "collections": [c.name for c in cols],
        "root_name": root.name if root else None,
        "object_counts": {"total": len(objs), "meshes": len(mesh_objs), "lights": len(light_objs)},
        "geometry": {"verts": total_verts, "polys": total_polys, "components": n_comp},
        "bounds_local": {
            "x": [round(bmin.x, 4), round(bmax.x, 4)],
            "y": [round(bmin.y, 4), round(bmax.y, 4)],
            "z": [round(bmin.z, 4), round(bmax.z, 4)],
        },
        "gates": {
            "massing_leaks": len(massing_leaks),
            "unparented_objects": len(unparented),
            "stray_cameras": len(stray_cameras),
            "stray_curves_fonts": len(stray_curves_fonts),
            "visible_area_lights": len(visible_lights),
            "flat_2node_shaders": len(flat_shaders),
            "unpacked_images": len(unpacked_images),
            "packed_images": len(bpy.data.images) - len(unpacked_images),
            "non_manifold_edges": non_manifold_edges,
            "inverted_closed_shells": len(inverted_shells),
            "mirrored_art_faces": len(mirrored_art_faces),
            "sat_4mm": {"diff_mesh": len(sat4[0]), "cross_mat": len(sat4[1]), "same_mat": len(sat4[2])},
            "sat_6mm": {"diff_mesh": len(sat6[0]), "cross_mat": len(sat6[1]), "same_mat": len(sat6[2])},
            "floating_18mm": len(floating_18),
            "floating_25mm": len(floating_25),
            "glass_panes_checked": glass_panes_checked,
            "blocked_glazing": len(blocked_glazing),
        },
        "details": {
            "massing_leaks": massing_leaks[:20],
            "flat_shaders": flat_shaders[:20],
            "inverted_shells": inverted_shells[:20],
            "mirrored_art_faces": mirrored_art_faces[:20],
            "sat_4mm_diff": sat4[0][:15],
            "sat_4mm_cross": sat4[1][:15],
            "sat_4mm_same": sat4[2][:15],
            "sat_6mm_diff": sat6[0][:15],
            "sat_6mm_cross": sat6[1][:15],
            "sat_6mm_same": sat6[2][:15],
            "floating_18mm": floating_18[:25],
            "blocked_glazing": blocked_glazing[:20],
        },
    }
    os.makedirs(REV_DIR, exist_ok=True)
    with open(os.path.join(REV_DIR, "audit_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report["gates"], indent=2))
    if any(len(x) > 0 for x in [inverted_shells, mirrored_art_faces, sat6[0], sat6[1], sat6[2], floating_18, blocked_glazing]):
        print("NON-ZERO DETAILS:")
        for k, v in report["details"].items():
            if v:
                print(f"  {k} ({len(v)}):", v[:6])
    return report


# ==============================================================================
# 2. CYCLES METAL GPU RENDER SUITE (EXTERIOR + INTERIOR + FULL-FLOOR CUTAWAYS)
# ==============================================================================
def setup_cycles_render(samples=36, res_x=1280, res_y=800):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    # Blender 5.3 Nishita daylight sky
    w = bpy.data.worlds.new("AuditSky")
    scene.world = w
    w.use_nodes = True
    nodes = w.node_tree.nodes
    links = w.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputWorld")
    bg = nodes.new("ShaderNodeBackground")
    sky = nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(52.0)
    bg.inputs["Strength"].default_value = 0.095
    links.new(sky.outputs["Color"], bg.inputs["Color"])
    links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_ground_stage():
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=90.0)
    me = bpy.data.meshes.new("_TempGroundMesh")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("_TempLawn")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.22, 0.09, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(m)
    ob = bpy.data.objects.new("_TempGround", me)
    ob.location = (0, 0, -0.004)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def render_cam(name, out_path, loc_uvz, tgt_uvz, lens=28.0, exposure=0.0):
    scene = bpy.context.scene
    scene.view_settings.exposure = exposure
    cam_d = bpy.data.cameras.new(name)
    cam_d.lens = lens
    cam_d.clip_start = 0.05
    cam_d.clip_end = 400.0
    cam_o = bpy.data.objects.new(name, cam_d)
    scene.collection.objects.link(cam_o)
    cam_o.location = uvz(*loc_uvz)
    direction = uvz(*tgt_uvz) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_o
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam_o, do_unlink=True)
    bpy.data.cameras.remove(cam_d, do_unlink=True)
    print("Rendered:", out_path)


def render_cutaway(out_path, z_cut, title_tag):
    """Non-destructive boolean/bisect cutaway in memory (never saves over .blend!) showing full floor layout."""
    scene = bpy.context.scene
    # Duplicate all Asset_gamma_phi_beta meshes into temp cutaway copies clipped above z_cut
    col = bpy.data.collections.get("Asset_gamma_phi_beta")
    orig_meshes = [o for o in col.objects if o.type == "MESH"]
    temp_objs = []
    for o in orig_meshes:
        o.hide_render = True
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        # Bisect at z_cut and remove everything strictly above z_cut
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
        me = bpy.data.meshes.new(o.name + "_Cut_" + title_tag)
        bm.to_mesh(me)
        bm.free()
        for mat in o.data.materials:
            me.materials.append(mat)
        co = bpy.data.objects.new(o.name + "_Cut_" + title_tag, me)
        scene.collection.objects.link(co)
        temp_objs.append(co)

    # Render clean high orthographic-like top cutaway framing 100% of entire 39 m building + BOTH stair towers uncropped!
    render_cam(f"Cam_{title_tag}", out_path, (0.0, -4.0, 56.0), (0.0, 0.0, z_cut - 1.5), lens=27.0, exposure=0.25)

    for co in temp_objs:
        me = co.data
        bpy.data.objects.remove(co, do_unlink=True)
        bpy.data.meshes.remove(me, do_unlink=True)
    for o in orig_meshes:
        o.hide_render = False


def run_renders():
    os.makedirs(EXT_DIR, exist_ok=True)
    os.makedirs(INT_DIR, exist_ok=True)
    setup_cycles_render(samples=32, res_x=1280, res_y=800)
    ground = add_ground_stage()

    # Exterior Views (8 comprehensive views matching real architectural angles!)
    ext_views = [
        ("ext_01_nnw_front_hero.png",       (20.0, 34.0, 7.5),   (0.0, 2.0, 5.6),   34.0, 0.0),
        ("ext_02_archival_1979_angle.png",  (22.0, 29.0, 4.2),   (0.5, 3.0, 6.2),   32.0, 0.0),
        ("ext_03_nnw_entry_closeup.png",    (5.8, 26.2, 2.8),    (1.8, 16.5, 2.8),  32.0, 0.0),
        ("ext_04_ene_long_elevation.png",   (36.0, 0.0, 6.5),    (0.0, 0.0, 5.8),   38.0, 0.0),
        ("ext_05_sse_parking_oblique.png",  (-20.0, -34.0, 7.5), (0.0, -2.0, 5.6),  34.0, 0.0),
        ("ext_06_wsw_long_elevation.png",   (-36.0, 0.0, 6.5),   (0.0, 0.0, 5.8),   38.0, 0.0),
        ("ext_07_aerial_roof_hero.png",     (24.0, 24.0, 34.0),  (0.0, 0.0, 6.0),   34.0, 0.0),
        ("ext_08_nnw_signage_canopy.png",   (3.4, 24.5, 4.4),    (1.9, 16.2, 4.4),  38.0, 0.0),
    ]
    for fn, loc, tgt, lens, exp in ext_views:
        render_cam(fn, os.path.join(EXT_DIR, fn), loc, tgt, lens, exp)

    # Interior Views (12 rich room & detail views proving every room + documented Delta Iota signature!)
    int_views = [
        ("int_01_1f_entry_foyer.png",           (2.4, 15.1, 1.75),   (7.8, 10.6, 1.50),  24.0, 0.35),
        ("int_02_1f_formal_lounge_hearth.png",  (8.6, 4.8, 1.65),    (2.2, 2.1, 1.40),   24.0, 0.35),
        ("int_03_1f_piano_conservatory.png",    (5.1, -5.6, 1.65),   (7.6, -7.6, 1.10),  26.0, 0.35),
        ("int_04_1f_wisteria_dining_hall.png",  (-8.8, 7.8, 1.80),   (-2.2, 1.5, 1.55),  24.0, 0.35),
        ("int_05_1f_commercial_kitchen.png",    (-8.2, -11.5, 1.75), (-2.2, -7.6, 1.25), 24.0, 0.35),
        ("int_06_1f_kitchen_sink_range.png",    (-4.6, -6.2, 1.55),  (-2.0, -7.8, 1.05), 26.0, 0.35),
        ("int_07_1f_study_library.png",         (-8.6, 14.9, 1.70),  (-3.5, 11.4, 1.35), 24.0, 0.35),
        ("int_08_1f_director_suite_powder.png", (9.0, -14.8, 1.65),  (6.2, -10.6, 1.20), 24.0, 0.35),
        ("int_09_2f_corridor_plaques.png",      (0.0, -10.5, 5.15),  (0.0, 6.0, 4.95),   24.0, 0.45),
        ("int_10_2f_bedroom_marimekko.png",     (8.8, 8.8, 5.15),    (4.0, 6.0, 4.65),   24.0, 0.40),
        ("int_11_2f_communal_spa_bath.png",     (-8.6, 2.4, 5.15),   (-3.2, 3.6, 4.75),  22.0, 0.40),
        ("int_12_nnw_stairwell_tower.png",      (-1.1, 16.2, 1.95),  (-1.8, 18.8, 2.60), 22.0, 0.45),
    ]
    for fn, loc, tgt, lens, exp in int_views:
        render_cam(fn, os.path.join(INT_DIR, fn), loc, tgt, lens, exp)

    # Full-Floor Uncropped Cutaways (1F, 2F, 3F)
    bpy.data.objects.remove(ground, do_unlink=True)
    render_cutaway(os.path.join(INT_DIR, "int_cut_01_floor1.png"), 2.95, "F1")
    render_cutaway(os.path.join(INT_DIR, "int_cut_02_floor2.png"), 6.45, "F2")
    render_cutaway(os.path.join(INT_DIR, "int_cut_03_floor3.png"), 9.95, "F3")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    audit_only = "--audit-only" in argv
    report = run_audit()
    if not audit_only:
        run_renders()
        # Write metadata.json
        meta = {
            "building_id": "gamma_phi_beta",
            "registry_id": "R212",
            "revision": "revision_r01",
            "asset_file": report["asset_file"],
            "asset_sha256": report["asset_sha256"],
            "asset_bytes": report["asset_bytes"],
            "bounds_local": report["bounds_local"],
            "object_counts": report["object_counts"],
            "geometry": report["geometry"],
            "gates": report["gates"],
            "renders_exterior": sorted(os.listdir(EXT_DIR)),
            "renders_interior": sorted(os.listdir(INT_DIR)),
        }
        with open(os.path.join(REV_DIR, "metadata.json"), "w") as f:
            json.dump(meta, f, indent=2)
        print("Saved metadata.json successfully!")


if __name__ == "__main__":
    main()
