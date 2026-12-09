#!/usr/bin/env python3
"""Independent Blender 5.3.1 fresh-open technical audit and verification probe
renderer for R192 SAMARA (samara_f6b8e61), review_r02.
"""
from __future__ import annotations

import hashlib
import json
import math
import time
from collections import Counter
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
ASSET_ID = "samara_f6b8e61"
ASSET_PATH = REPO / "modular" / "buildings" / f"{ASSET_ID}.blend"
EXPECTED_SHA = "3c43d7a50b47ee1547dead84fe27776465682f249e357806887296aa55cd211f"
OUT_DIR = REPO / "audit" / ASSET_ID / "second_pass" / "review_r02"
RENDERS_DIR = OUT_DIR / "renders"
RENDERS_DIR.mkdir(parents=True, exist_ok=True)

ANG = math.radians(-63.5)
UX, UY = math.cos(ANG), math.sin(ANG)
VX, VY = -math.sin(ANG), math.cos(ANG)
ANCHOR_X = -246.49671936035156
ANCHOR_Y = 1241.1124267578125


def to_world(lx: float, ly: float, z: float) -> Vector:
    return Vector((ANCHOR_X + UX * lx + VX * ly, ANCHOR_Y + UY * lx + VY * ly, z))


def to_local(w: Vector) -> tuple[float, float, float]:
    dx = w.x - ANCHOR_X
    dy = w.y - ANCHOR_Y
    return (round(dx * UX + dy * UY, 3), round(dx * VX + dy * VY, 3), round(w.z, 3))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clip_poly_2d(subj, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def isect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        d = dx1 * dy2 - dy1 * dx2
        if abs(d) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / d
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    out = list(subj)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp = out
        out = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(isect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(isect(s, e, a, b))
            s = e
    return out


def poly_area_2d(pts) -> float:
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return abs(a) * 0.5


def run_audit() -> dict:
    t0 = time.time()
    blend_sha = sha256_file(ASSET_PATH)
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
    sc = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    scene_ok = sc.name == f"Building_{ASSET_ID}"
    collection_ok = col is not None

    col_objs = list(col.objects) if col else []
    col_names = {o.name for o in col_objs}
    stray_objs = [o.name for o in sc.objects if o.name not in col_names]
    meshes = [o for o in col_objs if o.type == "MESH"]
    lights = [o for o in col_objs if o.type == "LIGHT"]
    cameras = [o.name for o in sc.objects if o.type == "CAMERA"]
    font_objs = [o.name for o in sc.objects if o.type == "FONT"]
    font_dbs = [f.name for f in bpy.data.fonts if f.name != "Bfont Regular"]
    ext_libs = [lb.filepath for lb in bpy.data.libraries]
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

    imgs = [i for i in bpy.data.images if i.name not in ("Render Result", "Viewer Node")]
    packed_imgs = [{"name": i.name, "size": list(i.size)} for i in imgs if i.packed_file is not None]
    unpacked_imgs = [{"name": i.name, "filepath": i.filepath} for i in imgs if i.packed_file is None]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    mesh_inv = []
    tris = []
    all_verts, all_polys = [], []
    opaque_verts, opaque_polys, opaque_meta = [], [], []
    glazing_panes = []
    total_closed_shells = 0
    inverted_shells = []
    non_manifold_edges_total = 0
    all_comps = []

    for ob in sorted(meshes, key=lambda o: o.name):
        me = ob.data
        mw = ob.matrix_world
        omn = Vector((1e9, 1e9, 1e9))
        omx = Vector((-1e9, -1e9, -1e9))
        for v in me.vertices:
            w = mw @ v.co
            for k in range(3):
                mn[k] = min(mn[k], w[k])
                mx[k] = max(mx[k], w[k])
                omn[k] = min(omn[k], w[k])
                omx[k] = max(omx[k], w[k])

        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        nm_edges = sum(1 for e in bm.edges if not e.is_manifold)
        non_manifold_edges_total += nm_edges

        visited = set()
        ob_closed = 0
        ob_inv = 0
        mats = [m.name if m else "NONE" for m in me.materials]
        for f in bm.faces:
            if f.index in visited:
                continue
            stack = [f]
            comp = []
            visited.add(f.index)
            while stack:
                cur = stack.pop()
                comp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            pts = [mw @ v.co for cf in comp for v in cf.verts]
            xs = [p.x for p in pts]
            ys = [p.y for p in pts]
            zs = [p.z for p in pts]
            cmats = sorted({mats[cf.material_index] for cf in comp if cf.material_index < len(mats)})
            all_comps.append((ob.name, cmats, min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))

            comp_edges = {e for cf in comp for e in cf.edges}
            if all(len(e.link_faces) == 2 for e in comp_edges):
                ob_closed += 1
                total_closed_shells += 1
                vol = 0.0
                c0 = mw @ comp[0].verts[0].co
                for cf in comp:
                    vs = [mw @ v.co - c0 for v in cf.verts]
                    for i in range(1, len(vs) - 1):
                        vol += vs[0].dot(vs[i].cross(vs[i + 1])) / 6.0
                if vol < -1e-7:
                    ob_inv += 1
                    if len(inverted_shells) < 20:
                        ctr = sum((mw @ cf.calc_center_median() for cf in comp), Vector()) / len(comp)
                        inverted_shells.append({
                            "obj": ob.name, "faces": len(comp), "vol": round(vol, 6), "local": to_local(ctr),
                        })
        bm.free()

        mesh_inv.append({
            "name": ob.name,
            "verts": len(me.vertices),
            "faces": len(me.polygons),
            "closed_shells": ob_closed,
            "inverted_shells": ob_inv,
            "non_manifold_edges": nm_edges,
            "mat_count": len(me.materials),
        })

        me.calc_loop_triangles()
        base_all = len(all_verts)
        for v in me.vertices:
            all_verts.append(mw @ v.co)
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            all_polys.append([base_all + vi for vi in p.vertices])
            is_glass = ("glass" in mname.lower()) or ("glaz" in mname.lower())
            if not is_glass:
                b_op = len(opaque_verts)
                for vi in p.vertices:
                    opaque_verts.append(mw @ me.vertices[vi].co)
                opaque_polys.append(list(range(b_op, b_op + len(p.vertices))))
                opaque_meta.append((ob.name, mname))
            elif p.area > 0.015:
                pts = [mw @ me.vertices[vi].co for vi in p.vertices]
                ctr = sum(pts, Vector()) / len(pts)
                nrm = (mw.to_3x3() @ p.normal).normalized()
                glazing_panes.append((ob.name, mname, ctr, nrm))

        for lt in me.loop_triangles:
            mname = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
            v0 = mw @ me.vertices[lt.vertices[0]].co
            v1 = mw @ me.vertices[lt.vertices[1]].co
            v2 = mw @ me.vertices[lt.vertices[2]].co
            n = (v1 - v0).cross(v2 - v0)
            area = n.length * 0.5
            if area < 1e-6:
                continue
            n.normalize()
            tris.append((ob.name, mname, (v0, v1, v2), n, area))

    # Fast C++ BVHTree SAT coplanar overlap audit (strict same-facing, 4mm & 6mm, >= 10 cm^2)
    t_sat = time.time()
    EPS = 0.0065
    bvh_verts, bvh_polys = [], []
    for _, _, (v0, v1, v2), _, _ in tris:
        x0, x1 = min(v0.x, v1.x, v2.x) - EPS, max(v0.x, v1.x, v2.x) + EPS
        y0, y1 = min(v0.y, v1.y, v2.y) - EPS, max(v0.y, v1.y, v2.y) + EPS
        z0, z1 = min(v0.z, v1.z, v2.z) - EPS, max(v0.z, v1.z, v2.z) + EPS
        b = len(bvh_verts)
        bvh_verts.extend([
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
        ])
        for q in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 3, 7, 4), (1, 2, 6, 5)):
            bvh_polys.append((b + q[0], b + q[1], b + q[2], b + q[3]))
    sat_bvh = BVHTree.FromPolygons(bvh_verts, bvh_polys)
    sat_counts = {
        "diff_mat_4mm": 0, "diff_mat_6mm": 0,
        "cross_obj_same_mat_4mm": 0, "cross_obj_same_mat_6mm": 0,
        "same_obj_same_mat_4mm": 0, "same_obj_same_mat_6mm": 0,
    }
    sat_samples = {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []}
    seen_pairs = set()
    for pa_i, pb_i in sat_bvh.overlap(sat_bvh):
        ia, ib = pa_i // 6, pb_i // 6
        if ia >= ib:
            continue
        pair = (ia, ib)
        if pair in seen_pairs:
            continue
        seen_pairs.add(pair)
        oa, ma, va, na, _ = tris[ia]
        ob_, mb, vb, nb_, _ = tris[ib]
        if na.dot(nb_) < 0.996:  # strict same-facing
            continue
        gap = max(abs((vb[0] - va[0]).dot(na)), abs((vb[1] - va[0]).dot(na)), abs((vb[2] - va[0]).dot(na)))
        if gap > 0.006:
            continue
        ref = Vector((1, 0, 0)) if abs(na.x) < 0.8 else Vector((0, 1, 0))
        u = na.cross(ref).normalized()
        v = na.cross(u).normalized()
        pa = [((p - va[0]).dot(u), (p - va[0]).dot(v)) for p in va]
        pb = [((p - va[0]).dot(u), (p - va[0]).dot(v)) for p in vb]
        if (pa[1][0] - pa[0][0]) * (pa[2][1] - pa[0][1]) - (pa[1][1] - pa[0][1]) * (pa[2][0] - pa[0][0]) < 0:
            pa.reverse()
        if (pb[1][0] - pb[0][0]) * (pb[2][1] - pb[0][1]) - (pb[1][1] - pb[0][1]) * (pb[2][0] - pb[0][0]) < 0:
            pb.reverse()
        ov_area = poly_area_2d(clip_poly_2d(pa, pb))
        if ov_area < 0.001:
            continue
        ctr = (va[0] + va[1] + va[2] + vb[0] + vb[1] + vb[2]) / 6.0
        if ma != mb:
            cat = "diff_mat"
            sat_counts["diff_mat_6mm"] += 1
            if gap <= 0.004:
                sat_counts["diff_mat_4mm"] += 1
        elif oa != ob_:
            cat = "cross_obj_same_mat"
            sat_counts["cross_obj_same_mat_6mm"] += 1
            if gap <= 0.004:
                sat_counts["cross_obj_same_mat_4mm"] += 1
        else:
            cat = "same_obj_same_mat"
            sat_counts["same_obj_same_mat_6mm"] += 1
            if gap <= 0.004:
                sat_counts["same_obj_same_mat_4mm"] += 1
        if len(sat_samples[cat]) < 20:
            sat_samples[cat].append({
                "gap_mm": round(gap * 1000.0, 2), "area_m2": round(ov_area, 5),
                "obj_a": oa, "mat_a": ma, "obj_b": ob_, "mat_b": mb, "local": to_local(ctr),
            })
    sat_sec = round(time.time() - t_sat, 2)

    # Full-scene 3D AABB contact-graph floating check (> 18mm gap, including box-in-box containment)
    n_comp = len(all_comps)
    TOL = 0.009  # +/- 9mm on each box = 18mm max gap
    adj = [[] for _ in range(n_comp)]
    # Sort-and-sweep along X axis for exact O(N log N) 3D AABB overlap including full containment
    order = sorted(range(n_comp), key=lambda i: all_comps[i][2])
    for idx_a in range(n_comp):
        ia = order[idx_a]
        _, _, ax0, ax1, ay0, ay1, az0, az1 = all_comps[ia]
        ax1_t = ax1 + 2.0 * TOL
        for idx_b in range(idx_a + 1, n_comp):
            ib = order[idx_b]
            _, _, bx0, bx1, by0, by1, bz0, bz1 = all_comps[ib]
            if bx0 > ax1_t:
                break
            if (by0 <= ay1 + 2.0 * TOL and by1 + 2.0 * TOL >= ay0 and
                    bz0 <= az1 + 2.0 * TOL and bz1 + 2.0 * TOL >= az0):
                adj[ia].append(ib)
                adj[ib].append(ia)
    grounded = set()
    queue = []
    for i, c in enumerate(all_comps):
        if c[6] <= 0.04:
            grounded.add(i)
            queue.append(i)
    while queue:
        u = queue.pop()
        for w in adj[u]:
            if w not in grounded:
                grounded.add(w)
                queue.append(w)
    floating_graph = []
    for i, c in enumerate(all_comps):
        if i not in grounded:
            cen = Vector(((c[2] + c[3]) * 0.5, (c[4] + c[5]) * 0.5, (c[6] + c[7]) * 0.5))
            floating_graph.append({"obj": c[0], "mats": c[1][:3], "zmin": round(c[6], 3), "local": to_local(cen)})

    bvh_opaque = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    bvh_all = BVHTree.FromPolygons(all_verts, all_polys)

    # Blocked glazing check
    blocked_glazing = []
    for obn, mn_, ctr, nrm in glazing_panes:
        h_pos = bvh_opaque.ray_cast(ctr + nrm * 0.015, nrm, 0.25)
        h_neg = bvh_opaque.ray_cast(ctr - nrm * 0.015, -nrm, 0.25)
        if h_pos[0] is not None and h_neg[0] is not None:
            blocked_glazing.append({
                "obj": obn, "local": to_local(ctr),
                "pos_hit": opaque_meta[h_pos[2]], "pos_dist_mm": round(h_pos[3] * 1000.0, 1),
                "neg_hit": opaque_meta[h_neg[2]], "neg_dist_mm": round(h_neg[3] * 1000.0, 1),
            })

    # Direct sky leaks from interior lights
    sky_leaks = []
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for lobj in lights:
        lp = lobj.matrix_world.translation
        leak_hits = 0
        for k in range(128):
            y = 0.05 + 0.94 * (k + 0.5) / 128.0
            r = math.sqrt(max(0.0, 1.0 - y * y))
            th = golden * k
            d = Vector((math.cos(th) * r, math.sin(th) * r, y)).normalized()
            if bvh_all.ray_cast(lp, d, 50.0)[0] is None:
                leak_hits += 1
        if leak_hits > 0:
            sky_leaks.append({"light": lobj.name, "local": to_local(lp), "upward_leak_rays": leak_hits})

    # Flat shader audit
    used_mats = {m for ob in meshes for m in ob.data.materials if m}
    flat_mats, pbr_mats, glass_emiss_mats = [], [], []
    for m in sorted(used_mats, key=lambda x: x.name):
        if not m.use_nodes or not m.node_tree:
            flat_mats.append(m.name)
            continue
        nodes = m.node_tree.nodes
        types = {n.type for n in nodes}
        if "EMISSION" in types or "BSDF_TRANSPARENT" in types or "BSDF_GLASS" in types or "glass" in m.name.lower():
            glass_emiss_mats.append(m.name)
            continue
        has_tex_or_proc = any(t in types for t in ("TEX_IMAGE", "TEX_NOISE", "TEX_MUSGRAVE", "TEX_VORONOI", "TEX_WAVE", "TEX_BRICK", "TEX_CHECKER", "TEX_GRADIENT", "BUMP", "NORMAL_MAP"))
        bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
        linked_inputs = 0
        if bsdf:
            for inp_name in ("Base Color", "Roughness", "Normal", "Metallic", "Emission Color"):
                if inp_name in bsdf.inputs and bsdf.inputs[inp_name].is_linked:
                    linked_inputs += 1
            if "Emission Strength" in bsdf.inputs and bsdf.inputs["Emission Strength"].default_value > 0.05:
                glass_emiss_mats.append(m.name)
                continue
        if has_tex_or_proc and linked_inputs >= 1:
            pbr_mats.append(m.name)
        else:
            flat_mats.append(m.name)

    # Check ALL faces for negative UV winding
    neg_uv_total = 0
    neg_uv_by_mat = Counter()
    for ob in meshes:
        me = ob.data
        uv_layer = me.uv_layers.active
        if not uv_layer:
            continue
        for p in me.polygons:
            uvs = [uv_layer.data[li].uv for li in p.loop_indices]
            if len(uvs) >= 3:
                area_uv = 0.0
                for i in range(1, len(uvs) - 1):
                    a = uvs[i] - uvs[0]
                    b = uvs[i + 1] - uvs[0]
                    area_uv += a.x * b.y - a.y * b.x
                if area_uv < -1e-6:
                    neg_uv_total += 1
                    mname = me.materials[p.material_index].name if (p.material_index < len(me.materials) and me.materials[p.material_index]) else "NONE"
                    neg_uv_by_mat[mname] += 1

    report = {
        "asset_id": ASSET_ID,
        "revision": "revision_r02",
        "blend_sha256": blend_sha,
        "sha256_match": blend_sha == EXPECTED_SHA,
        "blender_version": bpy.app.version_string,
        "scene_ok": scene_ok,
        "scene_name": sc.name,
        "collection_ok": collection_ok,
        "collection_name": col.name if col else None,
        "stray_objects": stray_objs,
        "cameras": cameras,
        "font_objects": font_objs,
        "font_datablocks": font_dbs,
        "external_libraries": ext_libs,
        "packed_images_count": len(packed_imgs),
        "unpacked_images_count": len(unpacked_imgs),
        "light_count": len(lights),
        "bad_visible_lights": bad_lights,
        "bounds_world_m": [[round(mn.x, 4), round(mx.x, 4)], [round(mn.y, 4), round(mx.y, 4)], [round(mn.z, 4), round(mx.z, 4)]],
        "mesh_count": len(meshes),
        "total_verts": sum(m["verts"] for m in mesh_inv),
        "total_faces": sum(m["faces"] for m in mesh_inv),
        "total_closed_shells": total_closed_shells,
        "inverted_closed_shells_count": len(inverted_shells),
        "inverted_closed_shells": inverted_shells,
        "non_manifold_edges_total": non_manifold_edges_total,
        "mesh_inventory": mesh_inv,
        "sat_overlaps": sat_counts,
        "sat_samples": sat_samples,
        "sat_seconds": sat_sec,
        "floating_graph_18mm_count": len(floating_graph),
        "floating_graph_18mm_samples": floating_graph[:20],
        "glazing_panes_checked": len(glazing_panes),
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:15],
        "direct_sky_leaks_count": len(sky_leaks),
        "direct_sky_leaks": sky_leaks,
        "pbr_summary": {
            "total": len(used_mats),
            "pbr_or_textured": len(pbr_mats),
            "glass_or_emissive": len(glass_emiss_mats),
            "flat": len(flat_mats),
            "flat_names": flat_mats,
        },
        "neg_uv_faces_total": neg_uv_total,
        "neg_uv_by_mat": dict(neg_uv_by_mat),
        "audit_seconds": round(time.time() - t0, 2),
    }
    (OUT_DIR / "inspection_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"AUDIT DONE in {report['audit_seconds']}s | SAT={sat_counts} | inv={len(inverted_shells)} | float18={len(floating_graph)} | flat={len(flat_mats)} | negUV={neg_uv_total} | sky_leaks={len(sky_leaks)}")
    return report


def setup_render_rig():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    sc.cycles.device = "GPU"
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"
    sc.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("VerifierWorld")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(140.0)
    bg.inputs["Strength"].default_value = 0.50
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    me = bpy.data.meshes.new("VGround")
    me.from_pydata([to_world(x, y, -0.004) for x, y in [(-25, -25), (25, -25), (25, 25), (-25, 25)]], [], [(0, 1, 2, 3)])
    gm = bpy.data.materials.new("VGroundMat")
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.22, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    gob = bpy.data.objects.new("VGround", me)
    sc.collection.objects.link(gob)

    cd = bpy.data.cameras.new("VCam")
    cam = bpy.data.objects.new("VCam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam, bg


def render_probe(sc, cam, fname: str, loc_l, tgt_l, lens=28.0, samples=48):
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 800
    sc.cycles.samples = samples
    wl = to_world(*loc_l)
    wt = to_world(*tgt_l)
    cam.location = wl
    cam.data.type = "PERSP"
    cam.data.lens = lens
    cam.rotation_euler = (wt - wl).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(RENDERS_DIR / fname)
    bpy.ops.render.render(write_still=True)


def main():
    run_audit()
    sc, cam, bg = setup_render_rig()

    bg.inputs["Strength"].default_value = 0.50
    ext_probes = [
        ("r02_v_ext_01_entry_canopy_soleri.png", (4.2, -8.5, 2.15), (1.3, -3.5, 2.35), 36.0),
        ("r02_v_ext_02_dining_mitered_corner.png", (-6.0, 13.5, 2.8), (0.8, 6.8, 1.8), 28.0),
        ("r02_v_ext_03_study_wsw_facade.png", (-3.2, -9.2, 1.85), (-7.2, -4.0, 1.6), 28.0),
    ]
    for fn, loc, tgt, lens in ext_probes:
        render_probe(sc, cam, fn, loc, tgt, lens=lens, samples=48)

    bg.inputs["Strength"].default_value = 0.35
    int_probes = [
        ("r02_v_int_01_dining_chairs_screen.png", (2.8, 5.2, 1.70), (-0.5, 7.6, 1.45), 24.0),
        ("r02_v_int_02_living_hearth_drapes.png", (6.5, 1.0, 1.55), (2.2, 2.8, 1.30), 24.0),
        ("r02_v_int_03_guest_jamb_desk.png", (-10.0, 0.8, 1.75), (-10.6, 3.6, 1.75), 26.0),
        ("r02_v_int_04_hall_bath.png", (-3.9, -1.4, 1.75), (-2.6, -3.4, 1.15), 18.0),
        ("r02_v_int_05_master_bath.png", (-7.1, 1.4, 1.75), (-7.9, 3.6, 1.20), 18.0),
    ]
    for fn, loc, tgt, lens in int_probes:
        render_probe(sc, cam, fn, loc, tgt, lens=lens, samples=48)

    print("ALL 8 INDEPENDENT PROBES RENDERED.")


if __name__ == "__main__":
    main()
