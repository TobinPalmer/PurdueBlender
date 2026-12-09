#!/usr/bin/env python3
"""Independent Blender 5.3.1 fresh-open technical audit and verification probe
renderer for R192 SAMARA (massing_samara_f6b8e61), review_r01.
"""
from __future__ import annotations

import hashlib
import json
import math
import time
from collections import defaultdict
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
ASSET_ID = "massing_samara_f6b8e61"
ASSET_PATH = REPO / "modular" / "buildings" / f"{ASSET_ID}.blend"
OUT_DIR = REPO / "audit" / ASSET_ID / "second_pass" / "review_r01"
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

    # Bounds, mesh inventory, closed-shell inverted normals, triangles for SAT
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    mesh_inv = []
    tris = []
    all_verts, all_polys, all_meta = [], [], []
    opaque_verts, opaque_polys, opaque_meta = [], [], []
    glazing_panes = []
    total_closed_shells = 0
    inverted_shells = []
    non_manifold_edges_total = 0

    for ob in meshes:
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

        # BMesh shell & manifold inspection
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
            # Check if closed manifold shell
            comp_edges = set()
            for cf in comp:
                for e in cf.edges:
                    comp_edges.add(e)
            is_closed = all(len(e.link_faces) == 2 for e in comp_edges)
            if is_closed:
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
                            "obj": ob.name,
                            "faces": len(comp),
                            "vol": round(vol, 6),
                            "local": to_local(ctr),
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
            "local_bounds": [list(to_local(omn)), list(to_local(omx))],
        })

        # Gather polygons & triangles
        me.calc_loop_triangles()
        mats = [m.name if m else "NONE" for m in me.materials]
        base_all = len(all_verts)
        for v in me.vertices:
            all_verts.append(mw @ v.co)
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            idxs = [base_all + vi for vi in p.vertices]
            all_polys.append(idxs)
            all_meta.append((ob.name, mname))
            is_glass = ("glass" in mname.lower()) or ("glaz" in mname.lower())
            if not is_glass:
                b_op = len(opaque_verts)
                for vi in p.vertices:
                    opaque_verts.append(mw @ me.vertices[vi].co)
                opaque_polys.append(list(range(b_op, b_op + len(p.vertices))))
                opaque_meta.append((ob.name, mname))
            else:
                pts = [mw @ me.vertices[vi].co for vi in p.vertices]
                ctr = sum(pts, Vector()) / len(pts)
                nrm = (mw.to_3x3() @ p.normal).normalized()
                if p.area > 0.015:
                    glazing_panes.append((ob.name, mname, ctr, nrm, pts))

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
            tmn = Vector((min(v0.x, v1.x, v2.x), min(v0.y, v1.y, v2.y), min(v0.z, v1.z, v2.z)))
            tmx = Vector((max(v0.x, v1.x, v2.x), max(v0.y, v1.y, v2.y), max(v0.z, v1.z, v2.z)))
            tris.append((ob.name, mname, (v0, v1, v2), n, area, tmn, tmx))

    # SAT coplanar overlap audit at 4mm & 6mm
    t_sat = time.time()
    cell_sz = 0.5
    grid = defaultdict(list)
    for idx, t in enumerate(tris):
        tmn, tmx = t[5], t[6]
        ix0, ix1 = int(math.floor((tmn.x - 0.008) / cell_sz)), int(math.floor((tmx.x + 0.008) / cell_sz))
        iy0, iy1 = int(math.floor((tmn.y - 0.008) / cell_sz)), int(math.floor((tmx.y + 0.008) / cell_sz))
        iz0, iz1 = int(math.floor((tmn.z - 0.008) / cell_sz)), int(math.floor((tmx.z + 0.008) / cell_sz))
        for ix in range(ix0, ix1 + 1):
            for iy in range(iy0, iy1 + 1):
                for iz in range(iz0, iz1 + 1):
                    grid[(ix, iy, iz)].append(idx)

    seen_pairs = set()
    sat_counts = {
        "diff_mat_4mm": 0, "diff_mat_6mm": 0,
        "cross_obj_same_mat_4mm": 0, "cross_obj_same_mat_6mm": 0,
        "same_obj_same_mat_4mm": 0, "same_obj_same_mat_6mm": 0,
    }
    sat_samples = {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []}

    for bucket in grid.values():
        nb = len(bucket)
        for i in range(nb):
            ia = bucket[i]
            oa, ma, va, na, _, amn, amx = tris[ia]
            for j in range(i + 1, nb):
                ib = bucket[j]
                pair = (ia, ib) if ia < ib else (ib, ia)
                if pair in seen_pairs:
                    continue
                seen_pairs.add(pair)
                ob_, mb, vb, nb_, _, bmn, bmx = tris[ib]
                if (amx.x + 0.007 < bmn.x or bmx.x + 0.007 < amn.x or
                        amx.y + 0.007 < bmn.y or bmx.y + 0.007 < amn.y or
                        amx.z + 0.007 < bmn.z or bmx.z + 0.007 < amn.z):
                    continue
                if abs(na.dot(nb_)) < 0.996:
                    continue
                # Check plane distance
                d0 = abs((vb[0] - va[0]).dot(na))
                d1 = abs((vb[1] - va[0]).dot(na))
                d2 = abs((vb[2] - va[0]).dot(na))
                gap = max(d0, d1, d2)
                if gap > 0.006:
                    continue
                # 2D projection
                ref = Vector((1, 0, 0)) if abs(na.x) < 0.8 else Vector((0, 1, 0))
                u = na.cross(ref).normalized()
                v = na.cross(u).normalized()
                pa = [((p - va[0]).dot(u), (p - va[0]).dot(v)) for p in va]
                pb = [((p - va[0]).dot(u), (p - va[0]).dot(v)) for p in vb]
                if (pa[1][0] - pa[0][0]) * (pa[2][1] - pa[0][1]) - (pa[1][1] - pa[0][1]) * (pa[2][0] - pa[0][0]) < 0:
                    pa.reverse()
                if (pb[1][0] - pb[0][0]) * (pb[2][1] - pb[0][1]) - (pb[1][1] - pb[0][1]) * (pb[2][0] - pb[0][0]) < 0:
                    pb.reverse()
                inter = clip_poly_2d(pa, pb)
                ov_area = poly_area_2d(inter)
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
                        "gap_mm": round(gap * 1000.0, 2),
                        "area_m2": round(ov_area, 5),
                        "obj_a": oa, "mat_a": ma,
                        "obj_b": ob_, "mat_b": mb,
                        "local": to_local(ctr),
                    })
    sat_sec = round(time.time() - t_sat, 2)

    # Build opaque BVH for glazing, floating, and sky-leak audits
    bvh_opaque = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    bvh_all = BVHTree.FromPolygons(all_verts, all_polys)

    # Floating furniture/fixture island audit (>18mm and >25mm)
    floating_18 = []
    floating_25 = []
    furn_objs = [o for o in meshes if any(k in o.name.lower() for k in ("furn", "interior", "decor", "fixture", "accessor", "kitchen", "bath"))]
    for ob in furn_objs:
        me = ob.data
        mw = ob.matrix_world
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        visited = set()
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
            zmin = min(p.z for p in pts)
            zmax = max(p.z for p in pts)
            if zmin < 0.08:
                continue
            xs = [p.x for p in pts]
            ys = [p.y for p in pts]
            cx = (min(xs) + max(xs)) * 0.5
            cy = (min(ys) + max(ys)) * 0.5
            cz = (zmin + zmax) * 0.5
            # Check support in 6 directions: down from bottom, up from top (ceiling), and 4 horizontals (wall mounted)
            min_gap = 999.0
            # Down rays (5 points near bottom)
            dx = max(0.01, (max(xs) - min(xs)) * 0.35)
            dy = max(0.01, (max(ys) - min(ys)) * 0.35)
            for ox, oy in [(cx, cy), (cx - dx, cy), (cx + dx, cy), (cx, cy - dy), (cx, cy + dy)]:
                hit = bvh_all.ray_cast(Vector((ox, oy, zmin - 0.002)), Vector((0, 0, -1)), 5.0)
                if hit[0] is not None:
                    min_gap = min(min_gap, hit[3] + 0.002)
            # Up ray (ceiling mounted like pendant lamps / recessed downlights)
            hit_u = bvh_all.ray_cast(Vector((cx, cy, zmax + 0.002)), Vector((0, 0, 1)), 2.0)
            if hit_u[0] is not None:
                min_gap = min(min_gap, hit_u[3] + 0.002)
            # 4 horizontal rays (wall mounted like shelves/art/mirrors)
            for dvec, start in [
                (Vector((UX, UY, 0)), Vector((cx, cy, cz))),
                (Vector((-UX, -UY, 0)), Vector((cx, cy, cz))),
                (Vector((VX, VY, 0)), Vector((cx, cy, cz))),
                (Vector((-VX, -VY, 0)), Vector((cx, cy, cz))),
            ]:
                # start slightly outside own bbox along dvec
                proj = max((p - start).dot(dvec) for p in pts)
                h = bvh_all.ray_cast(start + dvec * (proj + 0.002), dvec, 1.5)
                if h[0] is not None:
                    min_gap = min(min_gap, h[3] + 0.002)

            if min_gap > 0.018:
                mats_used = list({me.materials[cf.material_index].name for cf in comp if cf.material_index < len(me.materials) and me.materials[cf.material_index]})
                rec = {
                    "obj": ob.name,
                    "mats": mats_used[:3],
                    "gap_mm": round(min_gap * 1000.0, 1),
                    "zmin": round(zmin, 3),
                    "zmax": round(zmax, 3),
                    "local": to_local(Vector((cx, cy, cz))),
                }
                floating_18.append(rec)
                if min_gap > 0.025:
                    floating_25.append(rec)
        bm.free()

    # Exterior glazing check (both sides < 25cm for solid wall obstructions)
    blocked_glazing = []
    for obn, mn_, ctr, nrm, pts in glazing_panes:
        # Check both +nrm and -nrm at center for very close solid wall (<0.12m)
        h_pos = bvh_opaque.ray_cast(ctr + nrm * 0.015, nrm, 0.25)
        h_neg = bvh_opaque.ray_cast(ctr - nrm * 0.015, -nrm, 0.25)
        # If BOTH sides hit opaque within 25cm, it's sandwiched/blocked!
        if h_pos[0] is not None and h_neg[0] is not None:
            blocked_glazing.append({
                "obj": obn,
                "local": to_local(ctr),
                "pos_hit": opaque_meta[h_pos[2]] if h_pos[2] < len(opaque_meta) else None,
                "pos_dist_mm": round(h_pos[3] * 1000.0, 1),
                "neg_hit": opaque_meta[h_neg[2]] if h_neg[2] < len(opaque_meta) else None,
                "neg_dist_mm": round(h_neg[3] * 1000.0, 1),
            })

    # Direct sky leaks from interior lights (128 upward hemisphere rays per light)
    sky_leaks = []
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for lobj in lights:
        lp = lobj.matrix_world.translation
        leak_hits = 0
        for k in range(128):
            y = 0.05 + 0.94 * (k + 0.5) / 128.0  # strictly upward > ~3 deg
            r = math.sqrt(max(0.0, 1.0 - y * y))
            th = golden * k
            d = Vector((math.cos(th) * r, math.sin(th) * r, y)).normalized()
            h = bvh_all.ray_cast(lp, d, 50.0)
            if h[0] is None:
                leak_hits += 1
        if leak_hits > 0:
            sky_leaks.append({"light": lobj.name, "local": to_local(lp), "upward_leak_rays": leak_hits})

    # Material / PBR flat shader audit
    used_mats = set()
    for ob in meshes:
        for m in ob.data.materials:
            if m:
                used_mats.add(m)
    flat_mats = []
    pbr_mats = []
    glass_emiss_mats = []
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
        # Check if Principled BSDF has linked Base Color / Roughness / Normal
        bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
        linked_inputs = 0
        if bsdf:
            for inp_name in ("Base Color", "Roughness", "Normal", "Metallic", "Emission Color"):
                if inp_name in bsdf.inputs and bsdf.inputs[inp_name].is_linked:
                    linked_inputs += 1
            # Also check if emission strength > 0
            if "Emission Strength" in bsdf.inputs and bsdf.inputs["Emission Strength"].default_value > 0.05:
                glass_emiss_mats.append(m.name)
                continue
        if has_tex_or_proc and linked_inputs >= 1:
            pbr_mats.append(m.name)
        else:
            flat_mats.append(m.name)

    # Check mirrored UVs on image-textured faces (specifically art panels / rug / runner)
    mirrored_panels = []
    image_panels_checked = 0
    for ob in meshes:
        me = ob.data
        uv_layer = me.uv_layers.active
        if not uv_layer:
            continue
        mw = ob.matrix_world
        for p in me.polygons:
            if p.material_index >= len(me.materials) or not me.materials[p.material_index]:
                continue
            mat = me.materials[p.material_index]
            if not mat.use_nodes:
                continue
            img_nodes = [n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
            if not img_nodes:
                continue
            if not any(k in mat.name.lower() for k in ("screen", "rug", "runner", "art", "japanese")):
                continue
            image_panels_checked += 1
            uvs = [uv_layer.data[li].uv for li in p.loop_indices]
            if len(uvs) >= 3:
                area_uv = 0.0
                for i in range(1, len(uvs) - 1):
                    a = uvs[i] - uvs[0]
                    b = uvs[i + 1] - uvs[0]
                    area_uv += a.x * b.y - a.y * b.x
                if area_uv < -1e-6:
                    ctr = sum((mw @ me.vertices[vi].co for vi in p.vertices), Vector()) / len(p.vertices)
                    mirrored_panels.append({
                        "obj": ob.name, "mat": mat.name, "uv_signed_area": round(area_uv, 5), "local": to_local(ctr)
                    })

    report = {
        "asset_id": ASSET_ID,
        "revision": "revision_r01",
        "blend_sha256": blend_sha,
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
        "packed_images": packed_imgs,
        "unpacked_images": unpacked_imgs,
        "light_count": len(lights),
        "bad_visible_lights": bad_lights,
        "bounds_world_m": [[round(mn.x, 4), round(mx.x, 4)], [round(mn.y, 4), round(mx.y, 4)], [round(mn.z, 4), round(mx.z, 4)]],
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
        "floating_18mm_count": len(floating_18),
        "floating_25mm_count": len(floating_25),
        "floating_25mm_samples": floating_25[:25],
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
        "image_panels_checked": image_panels_checked,
        "mirrored_panels_count": len(mirrored_panels),
        "mirrored_panels": mirrored_panels[:15],
        "audit_seconds": round(time.time() - t0, 2),
    }
    (OUT_DIR / "inspection_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"AUDIT DONE in {report['audit_seconds']}s | SAT={sat_counts} | inv={len(inverted_shells)} | float25={len(floating_25)} | flat={len(flat_mats)} | sky_leaks={len(sky_leaks)}")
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

    # Exterior verification probes
    bg.inputs["Strength"].default_value = 0.50
    ext_probes = [
        ("r01_v_ext_01_entry_canopy_bug.png", (4.2, -8.5, 2.15), (1.3, -3.5, 2.35), 36.0),
        ("r01_v_ext_02_dining_ene_nnw.png", (-6.0, 13.5, 2.8), (0.8, 6.8, 1.8), 28.0),
        ("r01_v_ext_03_study_wsw_facade.png", (-5.5, -11.5, 1.9), (-6.8, -4.0, 1.6), 30.0),
    ]
    for fn, loc, tgt, lens in ext_probes:
        render_probe(sc, cam, fn, loc, tgt, lens=lens, samples=48)

    # Interior verification probes (including the 3 unrendered rooms: Master Bath, Hall Bath, Utility!)
    bg.inputs["Strength"].default_value = 0.35
    int_probes = [
        # Master Bath (~x: -8.3..-6.5, y: 1.5..4.2)
        ("r01_v_int_01_master_bath.png", (-7.1, 1.4, 1.75), (-7.9, 3.6, 1.20), 18.0),
        # Hall Bath (~x: -4.2..-2.1, y: -3.8..-1.2)
        ("r01_v_int_02_hall_bath.png", (-3.9, -1.4, 1.75), (-2.6, -3.4, 1.15), 18.0),
        # Utility Room (~x: -1.6..0.5, y: -1.5..0.8)
        ("r01_v_int_03_utility_room.png", (-1.3, 0.5, 1.75), (0.1, -1.1, 1.15), 18.0),
        # Guest Bedroom window jamb daylight gap close-up
        ("r01_v_int_04_guest_bed_gap.png", (-10.0, 0.8, 1.75), (-10.6, 3.6, 1.75), 26.0),
        # Master Bedroom ceiling gap & bed/lamp close-up
        ("r01_v_int_05_master_bed_gap.png", (-6.2, 2.2, 1.75), (-3.2, 3.5, 1.85), 24.0),
        # Living Room fireplace + drape plank + blocky chair close-up
        ("r01_v_int_06_living_close.png", (6.5, 1.0, 1.55), (2.2, 2.8, 1.30), 24.0),
        # Dining Room Samara chairs + polka-dot screen + solid brick corner
        ("r01_v_int_07_dining_close.png", (2.8, 5.2, 1.70), (-0.5, 7.6, 1.45), 24.0),
    ]
    for fn, loc, tgt, lens in int_probes:
        render_probe(sc, cam, fn, loc, tgt, lens=lens, samples=48)

    print("ALL 10 INDEPENDENT PROBES RENDERED.")


if __name__ == "__main__":
    main()
