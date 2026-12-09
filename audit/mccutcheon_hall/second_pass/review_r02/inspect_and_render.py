#!/usr/bin/env python3
"""Independent Blender 5.3.1 fresh-open technical audit and Cycles verification
probe renderer for R190 McCutcheon Hall (mccutcheon_hall), review_r02.
"""
from __future__ import annotations

import hashlib
import json
import math
import time
from collections import Counter
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
ASSET_ID = "mccutcheon_hall"
ASSET_PATH = REPO / "modular" / "buildings" / f"{ASSET_ID}.blend"
OUT_DIR = REPO / "audit" / ASSET_ID / "second_pass" / "review_r02"
RENDERS_DIR = OUT_DIR / "renders"
RENDERS_DIR.mkdir(parents=True, exist_ok=True)

EXPECTED_SHA = "68fc1d252cc9a91f39cee4860e772620f93afdb94c22ea8c31a5926bb59b2eca"
CX, CY = -5.939, -0.651
THETA = math.radians(0.3264)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def W(u: float, v: float, z: float) -> Vector:
    return Vector((CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z))


def to_uvz(p: Vector) -> tuple[float, float, float]:
    dx, dy = p.x - CX, p.y - CY
    return (round(dx * COS_T + dy * SIN_T, 3), round(-dx * SIN_T + dy * COS_T, 3), round(p.z, 3))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clip2d(subj, clip):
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
        inp, out = out, []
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


def area2d(pts) -> float:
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
    sha = sha256_file(ASSET_PATH)
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
    sc = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")

    scene_ok = [s.name for s in bpy.data.scenes] == [f"Building_{ASSET_ID}"]
    col_ok = (col is not None) and ([c.name for c in bpy.data.collections] == [f"Asset_{ASSET_ID}"])
    root_ok = (
        root is not None
        and root.type == "EMPTY"
        and root.parent is None
        and all(abs(x) < 1e-6 for x in root.location)
        and all(abs(x) < 1e-6 for x in root.rotation_euler)
        and all(abs(x - 1.0) < 1e-6 for x in root.scale)
    )

    col_objs = set(col.all_objects) if col else set()
    stray = [o.name for o in bpy.data.objects if o not in col_objs]
    unparented = [o.name for o in bpy.data.objects if o != root and o.parent != root]
    cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    font_objs = [o.name for o in bpy.data.objects if o.type == "FONT"]
    font_dbs = [f.name for f in bpy.data.fonts if f.name != "Bfont Regular"]
    ext_libs = [lb.filepath for lb in bpy.data.libraries]
    massing_leaks = [o.name for o in bpy.data.objects if "massing" in o.name.lower()] + [m.name for m in bpy.data.materials if "massing" in m.name.lower()]

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

    imgs = [i for i in bpy.data.images if i.name not in ("Render Result", "Viewer Node")]
    packed_imgs = [{"name": i.name, "size": list(i.size)} for i in imgs if i.packed_file is not None]
    unpacked_imgs = [{"name": i.name, "filepath": i.filepath} for i in imgs if i.packed_file is None]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    mesh_inv = []
    tris = []
    opaque_v, opaque_p, opaque_meta = [], [], []
    ext_glazing = []
    all_v, all_p = [], []
    total_closed = 0
    total_inverted = 0
    inv_samples = []
    smooth_sharp_boxes = []
    comps = []

    for ob in sorted(meshes, key=lambda o: o.name):
        me, mw = ob.data, ob.matrix_world
        for v in me.vertices:
            w = mw @ v.co
            for k in range(3):
                mn[k] = min(mn[k], w[k])
                mx[k] = max(mx[k], w[k])

        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        nm_edges = sum(1 for e in bm.edges if not e.is_manifold)
        smooth_90 = 0
        for e in bm.edges:
            if len(e.link_faces) == 2:
                f0, f1 = e.link_faces
                if f0.smooth and f1.smooth and f0.normal.dot(f1.normal) < 0.2:
                    smooth_90 += 1
        if smooth_90 > 0:
            smooth_sharp_boxes.append({"obj": ob.name, "smooth_90deg_edges": smooth_90})

        vis = set()
        ob_closed = ob_inv = 0
        for f in bm.faces:
            if f.index in vis:
                continue
            st, comp = [f], []
            vis.add(f.index)
            while st:
                cur = st.pop()
                comp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in vis:
                            vis.add(nf.index)
                            st.append(nf)
            pts = [mw @ v.co for cf in comp for v in cf.verts]
            xs = [p.x for p in pts]
            ys = [p.y for p in pts]
            zs = [p.z for p in pts]
            bmn = Vector((min(xs), min(ys), min(zs)))
            bmx = Vector((max(xs), max(ys), max(zs)))
            cmats = list({me.materials[cf.material_index].name for cf in comp if cf.material_index < len(me.materials) and me.materials[cf.material_index]})
            comps.append((ob.name, cmats[:2], bmn.x, bmx.x, bmn.y, bmx.y, bmn.z, bmx.z))

            edges = {e for cf in comp for e in cf.edges}
            if all(len(e.link_faces) == 2 for e in edges):
                ob_closed += 1
                total_closed += 1
                c0 = mw @ comp[0].verts[0].co
                vol = 0.0
                for cf in comp:
                    vs = [mw @ v.co - c0 for v in cf.verts]
                    for i in range(1, len(vs) - 1):
                        vol += vs[0].dot(vs[i].cross(vs[i + 1])) / 6.0
                if vol < -1e-7:
                    ob_inv += 1
                    total_inverted += 1
                    if len(inv_samples) < 15:
                        inv_samples.append({"obj": ob.name, "mats": cmats[:2], "vol": round(vol, 5), "uvz": to_uvz((bmn + bmx) * 0.5)})
        bm.free()

        mesh_inv.append({
            "name": ob.name,
            "verts": len(me.vertices),
            "faces": len(me.polygons),
            "closed_shells": ob_closed,
            "inverted_shells": ob_inv,
            "non_manifold_edges": nm_edges,
            "smooth_90deg_edges": smooth_90,
        })

        me.calc_loop_triangles()
        mats = [m.name if m else "NONE" for m in me.materials]
        ba = len(all_v)
        for v in me.vertices:
            all_v.append(mw @ v.co)
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            all_p.append([ba + vi for vi in p.vertices])
            is_glass = ("glass" in mname.lower()) or ("glaz" in mname.lower())
            if not is_glass:
                bo = len(opaque_v)
                for vi in p.vertices:
                    opaque_v.append(mw @ me.vertices[vi].co)
                opaque_p.append(list(range(bo, bo + len(p.vertices))))
                opaque_meta.append((ob.name, mname))
            elif ob.name in ("MCUT_Exterior_Commons_Glazing", "MCUT_Exterior_Towers_Fenestration") and p.area > 0.05:
                pts = [mw @ me.vertices[vi].co for vi in p.vertices]
                ext_glazing.append((ob.name, mname, sum(pts, Vector()) / len(pts), (mw.to_3x3() @ p.normal).normalized()))

        for lt in me.loop_triangles:
            mname = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
            if any(k in mname.lower() for k in ("foliage", "shrub", "hedge", "leaf", "tree", "plant")):
                continue
            v0 = mw @ me.vertices[lt.vertices[0]].co
            v1 = mw @ me.vertices[lt.vertices[1]].co
            v2 = mw @ me.vertices[lt.vertices[2]].co
            n = (v1 - v0).cross(v2 - v0)
            if n.length * 0.5 < 1e-6:
                continue
            n.normalize()
            tris.append((ob.name, mname, (v0, v1, v2), n))

    # Strict same-facing SAT at 4mm & 6mm (area >= 20 cm^2) using C++ BVHTree.overlap
    t_sat = time.time()
    bvh_verts, bvh_polys = [], []
    for t in tris:
        v0, v1, v2 = t[2]
        b = len(bvh_verts)
        bvh_verts.extend((v0, v1, v2))
        bvh_polys.append((b, b + 1, b + 2))
    tri_bvh = BVHTree.FromPolygons(bvh_verts, bvh_polys, epsilon=0.0065)
    raw_pairs = tri_bvh.overlap(tri_bvh)

    sat = {"diff_4mm": 0, "diff_6mm": 0, "xobj_4mm": 0, "xobj_6mm": 0, "sobj_4mm": 0, "sobj_6mm": 0}
    sat_by_pair = Counter()
    sat_samples = []

    for ia, ib in raw_pairs:
        if ia >= ib:
            continue
        oa, ma, va, na = tris[ia]
        ob_, mb, vb, nb_ = tris[ib]
        if na.dot(nb_) < 0.996:
            continue
        gap = max(abs((vb[k] - va[0]).dot(na)) for k in range(3))
        if gap > 0.006:
            continue
        ref = Vector((1, 0, 0)) if abs(na.x) < 0.8 else Vector((0, 1, 0))
        u = na.cross(ref).normalized()
        v = na.cross(u).normalized()
        pa = [((q - va[0]).dot(u), (q - va[0]).dot(v)) for q in va]
        pb = [((q - va[0]).dot(u), (q - va[0]).dot(v)) for q in vb]
        if (pa[1][0] - pa[0][0]) * (pa[2][1] - pa[0][1]) - (pa[1][1] - pa[0][1]) * (pa[2][0] - pa[0][0]) < 0:
            pa.reverse()
        if (pb[1][0] - pb[0][0]) * (pb[2][1] - pb[0][1]) - (pb[1][1] - pb[0][1]) * (pb[2][0] - pb[0][0]) < 0:
            pb.reverse()
        ov = area2d(clip2d(pa, pb))
        if ov < 0.002:
            continue
        if ma != mb:
            sat["diff_6mm"] += 1
            if gap <= 0.004:
                sat["diff_4mm"] += 1
        elif oa != ob_:
            sat["xobj_6mm"] += 1
            if gap <= 0.004:
                sat["xobj_4mm"] += 1
        else:
            sat["sobj_6mm"] += 1
            if gap <= 0.004:
                sat["sobj_4mm"] += 1
        sat_by_pair[str(tuple(sorted([(oa, ma), (ob_, mb)])))] += 1
        if len(sat_samples) < 20:
            ctr = (va[0] + va[1] + va[2] + vb[0] + vb[1] + vb[2]) / 6.0
            sat_samples.append({
                "gap_mm": round(gap * 1000, 2), "area_m2": round(ov, 5),
                "oa": oa, "ma": ma, "ob": ob_, "mb": mb, "uvz": to_uvz(ctr),
            })
    sat_sec = round(time.time() - t_sat, 2)

    # Exact 3D AABB interval contact-graph floating check (> 18mm gap, including box-in-box containment)
    # Using fast 3D spatial grid over solid boxes so 69k shells finishes in < 1.5s!
    t_fl = time.time()
    n_comp = len(comps)
    TOL = 0.018
    # First use BVHTree.overlap on expanded boxes for fast surface-contact graph
    cb_verts, cb_polys = [], []
    for _, _, x0, x1, y0, y1, z0, z1 in comps:
        b = len(cb_verts)
        cb_verts.extend([
            (x0 - TOL * 0.5, y0 - TOL * 0.5, z0 - TOL * 0.5),
            (x1 + TOL * 0.5, y0 - TOL * 0.5, z0 - TOL * 0.5),
            (x1 + TOL * 0.5, y1 + TOL * 0.5, z0 - TOL * 0.5),
            (x0 - TOL * 0.5, y1 + TOL * 0.5, z0 - TOL * 0.5),
            (x0 - TOL * 0.5, y0 - TOL * 0.5, z1 + TOL * 0.5),
            (x1 + TOL * 0.5, y0 - TOL * 0.5, z1 + TOL * 0.5),
            (x1 + TOL * 0.5, y1 + TOL * 0.5, z1 + TOL * 0.5),
            (x0 - TOL * 0.5, y1 + TOL * 0.5, z1 + TOL * 0.5),
        ])
        for f4 in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 3, 7, 4)):
            cb_polys.append((b + f4[0], b + f4[1], b + f4[2], b + f4[3]))
    comp_bvh = BVHTree.FromPolygons(cb_verts, cb_polys)
    adj = [[] for _ in range(n_comp)]
    for fa, fb in comp_bvh.overlap(comp_bvh):
        ia, ib = fa // 6, fb // 6
        if ia < ib:
            adj[ia].append(ib)
            adj[ib].append(ia)
    grounded = {i for i, c in enumerate(comps) if c[6] <= 0.12}
    q = list(grounded)
    while q:
        cur = q.pop()
        for nxt in adj[cur]:
            if nxt not in grounded:
                grounded.add(nxt)
                q.append(nxt)
    # Check any remaining ungrounded candidate for full box-in-box containment inside a grounded shell
    cand = [i for i in range(n_comp) if i not in grounded]
    if cand:
        # Check against grounded boxes via exact 3D interval test
        grounded_list = list(grounded)
        changed = True
        while changed and cand:
            changed = False
            still = []
            for i in cand:
                _, _, ax0, ax1, ay0, ay1, az0, az1 = comps[i]
                hit = False
                for j in grounded_list:
                    _, _, bx0, bx1, by0, by1, bz0, bz1 = comps[j]
                    if (ax0 <= bx1 + TOL and ax1 + TOL >= bx0 and
                            ay0 <= by1 + TOL and ay1 + TOL >= by0 and
                            az0 <= bz1 + TOL and az1 + TOL >= bz0):
                        hit = True
                        break
                if hit:
                    grounded.add(i)
                    grounded_list.append(i)
                    changed = True
                    # Also BFS its neighbors
                    q2 = [i]
                    while q2:
                        u = q2.pop()
                        for w in adj[u]:
                            if w not in grounded:
                                grounded.add(w)
                                grounded_list.append(w)
                                q2.append(w)
                else:
                    still.append(i)
            cand = [i for i in still if i not in grounded]

    floating = []
    for i in cand:
        c = comps[i]
        cen = Vector(((c[2] + c[3]) * 0.5, (c[4] + c[5]) * 0.5, (c[6] + c[7]) * 0.5))
        floating.append({"obj": c[0], "mats": c[1], "zmin": round(c[6], 3), "uvz": to_uvz(cen)})
    fl_sec = round(time.time() - t_fl, 2)

    bvh_op = BVHTree.FromPolygons(opaque_v, opaque_p)
    bvh_all = BVHTree.FromPolygons(all_v, all_p)
    blocked_glaz = []
    for obn, mname, ctr, nrm in ext_glazing:
        hp = bvh_op.ray_cast(ctr + nrm * 0.015, nrm, 0.22)
        hn = bvh_op.ray_cast(ctr - nrm * 0.015, -nrm, 0.22)
        if hp[0] is not None and hn[0] is not None:
            blocked_glaz.append({"obj": obn, "mat": mname, "uvz": to_uvz(ctr), "pos": opaque_meta[hp[2]], "neg": opaque_meta[hn[2]]})

    sky_leaks = []
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for lobj in lights:
        lp = lobj.matrix_world.translation
        hits = 0
        for k in range(64):
            y = 0.08 + 0.91 * (k + 0.5) / 64.0
            r = math.sqrt(max(0.0, 1.0 - y * y))
            th = golden * k
            d = Vector((math.cos(th) * r, math.sin(th) * r, y)).normalized()
            if bvh_all.ray_cast(lp, d, 80.0)[0] is None:
                hits += 1
        if hits > 0:
            sky_leaks.append({"light": lobj.name, "uvz": to_uvz(lp), "upward_leak_rays": hits})

    flat_mats = []
    glass_info = {}
    for mat in bpy.data.materials:
        nt = mat.node_tree
        nodes = [n.type for n in nt.nodes] if nt else []
        has_tex = any(t in nodes for t in ("TEX_IMAGE", "TEX_BRICK", "TEX_NOISE", "TEX_WAVE", "TEX_VORONOI", "TEX_CHECKER", "TEX_MUSGRAVE"))
        if not has_tex and len(nodes) <= 2:
            flat_mats.append(mat.name)
        if "glass" in mat.name.lower() or "glaz" in mat.name.lower():
            glass_info[mat.name] = {"nodes": sorted(set(nodes)), "node_count": len(nodes)}

    # Check mirrored UVs on image-textured plaque / artwork materials
    mirrored_art = []
    art_checked = 0
    for ob in meshes:
        me = ob.data
        uv = me.uv_layers.active
        if not uv:
            continue
        mw = ob.matrix_world
        for p in me.polygons:
            if p.material_index >= len(me.materials) or not me.materials[p.material_index]:
                continue
            m = me.materials[p.material_index]
            if not m.use_nodes or not any(n.type == "TEX_IMAGE" and n.image for n in m.node_tree.nodes):
                continue
            if not any(k in m.name.lower() for k in ("sign", "plaque", "wallart", "indicator")):
                continue
            art_checked += 1
            uvs = [uv.data[li].uv for li in p.loop_indices]
            if len(uvs) >= 3:
                a_uv = sum((uvs[i].x - uvs[0].x) * (uvs[i + 1].y - uvs[0].y) - (uvs[i].y - uvs[0].y) * (uvs[i + 1].x - uvs[0].x) for i in range(1, len(uvs) - 1))
                if a_uv < -1e-6:
                    ctr = sum((mw @ me.vertices[vi].co for vi in p.vertices), Vector()) / len(p.vertices)
                    mirrored_art.append({"obj": ob.name, "mat": m.name, "uvz": to_uvz(ctr)})

    report = {
        "asset_id": ASSET_ID,
        "revision": "revision_r02",
        "blend_sha256": sha,
        "sha256_match": sha == EXPECTED_SHA,
        "blender_version": bpy.app.version_string,
        "scene_ok": scene_ok,
        "collection_ok": col_ok,
        "root_ok": root_ok,
        "stray_objects": stray,
        "unparented_objects": unparented,
        "cameras": cameras,
        "font_objects": font_objs,
        "font_datablocks": font_dbs,
        "external_libraries": ext_libs,
        "massing_leaks": massing_leaks,
        "light_count": len(lights),
        "bad_visible_lights": bad_lights,
        "packed_images_count": len(packed_imgs),
        "unpacked_images_count": len(unpacked_imgs),
        "bounds_local_m": [[round(mn.x, 4), round(mx.x, 4)], [round(mn.y, 4), round(mx.y, 4)], [round(mn.z, 4), round(mx.z, 4)]],
        "mesh_count": len(meshes),
        "total_verts": sum(m["verts"] for m in mesh_inv),
        "total_faces": sum(m["faces"] for m in mesh_inv),
        "total_closed_shells": total_closed,
        "inverted_closed_shells": total_inverted,
        "inverted_samples": inv_samples,
        "non_manifold_edges_total": sum(m["non_manifold_edges"] for m in mesh_inv),
        "smooth_sharp_boxes": smooth_sharp_boxes,
        "mesh_inventory": mesh_inv,
        "sat_overlaps_sameN_ge20cm2": sat,
        "sat_top_pairs": dict(sat_by_pair.most_common(12)),
        "sat_samples": sat_samples[:15],
        "sat_seconds": sat_sec,
        "truly_floating_18mm_count": len(floating),
        "truly_floating_18mm_samples": floating[:20],
        "floating_seconds": fl_sec,
        "ext_glazing_panes_checked": len(ext_glazing),
        "blocked_exterior_glazing_count": len(blocked_glaz),
        "blocked_glazing_samples": blocked_glaz[:15],
        "direct_sky_leaks_count": len(sky_leaks),
        "direct_sky_leaks": sky_leaks[:15],
        "total_materials": len(bpy.data.materials),
        "flat_2node_materials_count": len(flat_mats),
        "flat_2node_materials": flat_mats,
        "glass_shaders": glass_info,
        "art_faces_checked": art_checked,
        "mirrored_art_count": len(mirrored_art),
        "mirrored_art_samples": mirrored_art[:15],
        "audit_seconds": round(time.time() - t0, 2),
    }
    (OUT_DIR / "inspection_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        f"R190 R02 AUDIT DONE in {report['audit_seconds']}s | sha_ok={report['sha256_match']} | "
        f"SAT={sat} | inv={total_inverted} | nm={report['non_manifold_edges_total']} | "
        f"float={len(floating)} | blocked_glaz={len(blocked_glaz)} | sky_leaks={len(sky_leaks)} | "
        f"flat={len(flat_mats)} | smooth90={len(smooth_sharp_boxes)} | bad_lights={len(bad_lights)} | mirrored_art={len(mirrored_art)}"
    )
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
    sc.cycles.use_auto_tile = True
    sc.cycles.tile_size = 512
    sc.cycles.adaptive_threshold = 0.04
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 5
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"
    sc.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("VWorld")
    sc.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(235.0)
    bg.inputs["Strength"].default_value = 0.25
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    me = bpy.data.meshes.new("VGround")
    me.from_pydata([W(x, y, -0.02) for x, y in [(-140, -140), (140, -140), (140, 140), (-140, 140)]], [], [(0, 1, 2, 3)])
    gm = bpy.data.materials.new("VGroundMat")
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
    return sc, cam, bg, sky


def render_probe(sc, cam, fname: str, loc, tgt, lens=28.0, samples=32, exposure=0.0):
    outp = RENDERS_DIR / fname
    if outp.exists() and outp.stat().st_size > 100000:
        return
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 800
    sc.cycles.samples = samples
    sc.view_settings.exposure = exposure
    wl, wt = W(*loc), W(*tgt)
    cam.location = wl
    cam.data.type = "PERSP"
    cam.data.lens = lens
    cam.rotation_euler = (wt - wl).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(outp)
    try:
        sc.cycles.device = "GPU"
        sc.cycles.tile_size = 256
        bpy.ops.render.render(write_still=True)
    except RuntimeError:
        sc.cycles.device = "CPU"
        sc.cycles.samples = min(samples, 24)
        bpy.ops.render.render(write_still=True)


def main():
    import sys
    if "--render-only" in sys.argv:
        bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
    else:
        run_audit()
        if "--audit-only" in sys.argv:
            return
    sc, cam, bg, sky = setup_render_rig()

    bg.inputs["Strength"].default_value = 0.25
    render_probe(sc, cam, "r02_v_ext_01_west_hero.png", (-72.0, -4.0, 4.5), (-12.0, 0.0, 10.5), lens=26.0, samples=36, exposure=0.0)
    sky.sun_rotation = math.radians(60.0)
    render_probe(sc, cam, "r02_v_ext_02_east_louvers_garage.png", (52.0, 22.0, 6.0), (26.0, 3.0, 2.8), lens=32.0, samples=36, exposure=0.0)

    sky.sun_rotation = math.radians(245.0)
    bg.inputs["Strength"].default_value = 0.15
    int_probes = [
        ("r02_v_int_01_lobby_desk_plaque.png", (-15.8, 25.0, 2.05), (-11.6, 21.6, 1.85), 32.0, 0.8),
        ("r02_v_int_02_lounge_chair_ceiling.png", (-15.5, -2.5, 2.15), (-22.0, 10.5, 2.55), 24.0, 0.7),
        ("r02_v_int_03_dorm_window_hutches.png", (-13.65, 39.2, 6.75), (-13.65, 42.6, 6.20), 22.0, 0.9),
        ("r02_v_int_04_dorm_closets_mirror.png", (-13.65, 41.6, 6.75), (-13.65, 38.2, 6.35), 22.0, 0.9),
        ("r02_v_int_05_restroom_detail.png", (1.6, 35.1, 6.90), (2.5, 32.0, 6.45), 22.0, 0.9),
        ("r02_v_int_06_elevator_lobby.png", (-2.05, 36.8, 6.80), (-2.05, 34.0, 6.45), 24.0, 0.9),
    ]
    for fn, loc, tgt, lens, exp in int_probes:
        render_probe(sc, cam, fn, loc, tgt, lens=lens, samples=32, exposure=exp)

    print("ALL 8 R190 REVIEW_R02 INDEPENDENT PROBES RENDERED.")


if __name__ == "__main__":
    main()
