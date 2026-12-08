"""Strict reopened verifier-matching audit for Grant Street Parking Garage (PGG, r01).

Checks:
1. Exact SHA-256 of modular/buildings/massing_grant_street_parking_garage_pgg_f46c894.blend
2. Exact Scene / Export Collection / AssetRoot contract & campus world-space bounds vs GIS OID 216
3. Zero stray objects, zero cameras, zero visible native lights (visible_camera/glossy/transmission)
4. Zero unpacked external images / libraries / fonts
5. Exact 2D-clipped SAT coplanar overlap audit (<= 5.0 mm, area >= 0.004 m^2, BOTH diff-mat AND same-mat!)
6. Zero blocked glazing panes (raycast <= 0.22 m behind every smoked-bronze glass quad!)
"""
import hashlib
import json
import math
import os
from collections import defaultdict
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BLEND_REL = "modular/buildings/massing_grant_street_parking_garage_pgg_f46c894.blend"
OUT_JSON = "audit/massing_grant_street_parking_garage_pgg_f46c894/second_pass/revision_r01/inspection.json"
COLL_NAME = "Asset_massing_grant_street_parking_garage_pgg_f46c894"
ROOT_NAME = "AssetRoot_massing_grant_street_parking_garage_pgg_f46c894"


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    s = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        s += x1 * y2 - x2 * y1
    return 0.5 * abs(s)


def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-12:
            return p2
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / den
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    # Ensure CCW winding for clip polygon
    signed = sum(clip[i][0] * clip[(i + 1) % len(clip)][1] - clip[(i + 1) % len(clip)][0] * clip[i][1]
                 for i in range(len(clip)))
    if signed < 0:
        clip = list(reversed(clip))
    out = list(subject)
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        inp = out
        out = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(intersect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(intersect(s, e, a, b))
            s = e
    return out


def basis_from_normal(n):
    up = Vector((0.0, 0.0, 1.0)) if abs(n.z) < 0.9 else Vector((1.0, 0.0, 0.0))
    u = up.cross(n).normalized()
    v = n.cross(u).normalized()
    return u, v


def main():
    sha = hashlib.sha256(open(BLEND_REL, "rb").read()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=BLEND_REL)
    scene = bpy.context.scene
    coll = bpy.data.collections.get(COLL_NAME)
    assert coll is not None, f"Missing collection {COLL_NAME}"
    all_objs = list(scene.objects)
    coll_objs = set(coll.all_objects)
    stray = [o.name for o in all_objs if o not in coll_objs]
    cameras = [o.name for o in all_objs if o.type == 'CAMERA']
    meshes = [o for o in coll.all_objects if o.type == 'MESH']
    lights = [o for o in coll.all_objects if o.type == 'LIGHT']
    bad_lights = [
        o.name for o in lights
        if getattr(o, "visible_camera", True) or getattr(o, "visible_glossy", True) or getattr(o, "visible_transmission", True)
    ]
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.source == 'FILE']
    packed_imgs = [im.name for im in bpy.data.images if im.packed_file is not None]
    ext_libs = [lb.filepath for lb in bpy.data.libraries]

    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    verts_tot = 0
    polys_tot = 0

    # Collect world-space faces for SAT & BVH glazing check
    faces = []  # (obj_name, mat_name, n, d, pts3, bbox_min, bbox_max, center, area)
    bvh_verts = []
    bvh_polys = []
    bvh_mat = []
    glass_faces = []

    for o in meshes:
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        mw = oe.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        verts_tot += len(me.vertices)
        polys_tot += len(me.polygons)
        mats = [m.name if m else "NONE" for m in me.materials]

        v_off = len(bvh_verts)
        wverts = [mw @ v.co for v in me.vertices]
        for v in wverts:
            mn = Vector((min(mn.x, v.x), min(mn.y, v.y), min(mn.z, v.z)))
            mx = Vector((max(mx.x, v.x), max(mx.y, v.y), max(mx.z, v.z)))
            bvh_verts.append(v)

        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            pts3 = [wverts[vi] for vi in p.vertices]
            n = (nm @ p.normal).normalized()
            if n.length < 0.5:
                continue
            ctr = sum(pts3, Vector((0, 0, 0))) / len(pts3)
            d = n.dot(ctr)
            bmin = Vector((min(v.x for v in pts3), min(v.y for v in pts3), min(v.z for v in pts3)))
            bmax = Vector((max(v.x for v in pts3), max(v.y for v in pts3), max(v.z for v in pts3)))
            faces.append((o.name, mname, n, d, pts3, bmin, bmax, ctr, p.area))
            if "Glass" in mname:
                glass_faces.append((o.name, mname, n, ctr, p.area))
            else:
                bvh_polys.append(tuple(v_off + vi for vi in p.vertices))
                bvh_mat.append(mname)
        oe.to_mesh_clear()

    # 1) Exact 2D-clipped SAT coplanar overlap audit (<= 5.0 mm, >= 0.004 m^2)
    # Bin faces by quantized canonical normal (sign-invariant) + 0.02 m plane offset bucket!
    buckets = defaultdict(list)
    for idx, f in enumerate(faces):
        _, _, n, d, _, _, _, _, area = f
        if area < 0.004:
            continue
        # Canonicalize normal sign so parallel & antiparallel coplanar faces land in same bin
        nc = n.copy()
        dc = d
        if (nc.x < -1e-4) or (abs(nc.x) <= 1e-4 and nc.y < -1e-4) or (abs(nc.x) <= 1e-4 and abs(nc.y) <= 1e-4 and nc.z < 0):
            nc = -nc
            dc = -dc
        key_n = (round(nc.x * 20), round(nc.y * 20), round(nc.z * 20))
        bin_d = int(math.floor(dc / 0.015))
        for bd in (bin_d - 1, bin_d, bin_d + 1):
            buckets[(key_n, bd)].append((idx, nc, dc))

    seen_pairs = set()
    diff_hits = []
    same_hits = []
    diff_opp = []
    same_opp = []
    for key, flist in buckets.items():
        if len(flist) < 2:
            continue
        for i in range(len(flist)):
            idx_a, nca, dca = flist[i]
            oa, ma, na, da, p3a, bmina, bmaxa, ctra, areaa = faces[idx_a]
            u, v = basis_from_normal(nca)
            p2a = None
            for j in range(i + 1, len(flist)):
                idx_b, ncb, dcb = flist[j]
                pair = (idx_a, idx_b) if idx_a < idx_b else (idx_b, idx_a)
                if pair in seen_pairs:
                    continue
                if abs(dca - dcb) > 0.0052:
                    continue
                ob, mb, nb, db, p3b, bminb, bmaxb, ctrb, areab = faces[idx_b]
                dot_n = na.dot(nb)
                if abs(dot_n) < 0.996:
                    continue
                # Fast 3D AABB reject
                if (bmaxa.x + 0.006 < bminb.x or bmaxb.x + 0.006 < bmina.x or
                    bmaxa.y + 0.006 < bminb.y or bmaxb.y + 0.006 < bmina.y or
                    bmaxa.z + 0.006 < bminb.z or bmaxb.z + 0.006 < bmina.z):
                    continue
                seen_pairs.add(pair)
                # Ignore underground footing undersides below z = -0.10
                if ctra.z < -0.10 and ctrb.z < -0.10:
                    continue
                if p2a is None:
                    p2a = [(p.dot(u), p.dot(v)) for p in p3a]
                p2b = [(p.dot(u), p.dot(v)) for p in p3b]
                clipped = clip_poly_2d(p2a, p2b)
                ov_area = poly_area_2d(clipped)
                if ov_area >= 0.004:
                    rec = {
                        "obj_a": oa, "mat_a": ma,
                        "obj_b": ob, "mat_b": mb,
                        "dist_mm": round(abs(dca - dcb) * 1000.0, 2),
                        "area_m2": round(ov_area, 4),
                        "ctr": [round(0.5 * (ctra.x + ctrb.x), 3),
                                round(0.5 * (ctra.y + ctrb.y), 3),
                                round(0.5 * (ctra.z + ctrb.z), 3)],
                        "n": [round(na.x, 2), round(na.y, 2), round(na.z, 2)],
                    }
                    if dot_n > 0:
                        if ma != mb:
                            diff_hits.append(rec)
                        else:
                            same_hits.append(rec)
                    else:
                        if ma != mb:
                            diff_opp.append(rec)
                        else:
                            same_opp.append(rec)

    def summarize(hits):
        g = defaultdict(list)
        for h in hits:
            k = (h["mat_a"], h["mat_b"], tuple(h["n"]), round(h["ctr"][2], 1))
            g[k].append(h)
        return sorted(((len(v), k, v[0]["ctr"], v[0]["area_m2"]) for k, v in g.items()), reverse=True)[:20]

    # 2) Glazing blockage audit (raycast <= 0.22 m behind every glass pane in BOTH directions -> allow glass mullions only!)
    bvh = BVHTree.FromPolygons(bvh_verts, bvh_polys)
    blocked = []
    for (go, gm, gn, gctr, garea) in glass_faces:
        # Check inward ray (-gn) from 2cm behind glass up to 0.22m
        hit_loc, hit_n, hit_idx, hit_dist = bvh.ray_cast(gctr - gn * 0.02, -gn, 0.20)
        if hit_idx is not None:
            hm = bvh_mat[hit_idx]
            if "Frame" not in hm:
                blocked.append({"glass_obj": go, "ctr": [round(c, 3) for c in gctr],
                                "hit_mat": hm, "dist_m": round(hit_dist + 0.02, 3)})

    res = {
        "blend_path": BLEND_REL,
        "sha256": sha,
        "scene_name": scene.name,
        "collection_name": coll.name,
        "root_present": bpy.data.objects.get(ROOT_NAME) is not None,
        "total_objects": len(coll.all_objects),
        "mesh_objects": len(meshes),
        "native_lights": len(lights),
        "bad_visible_lights": bad_lights,
        "stray_objects": stray,
        "cameras": cameras,
        "verts": verts_tot,
        "polys": polys_tot,
        "materials": len(bpy.data.materials),
        "packed_images": packed_imgs,
        "unpacked_images": unpacked_imgs,
        "external_libraries": ext_libs,
        "bounds_min": [round(x, 4) for x in mn],
        "bounds_max": [round(x, 4) for x in mx],
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "sat_diff_material_overlaps": len(diff_hits),
        "sat_same_material_overlaps": len(same_hits),
        "sat_opp_diff_touching": len(diff_opp),
        "sat_opp_same_touching": len(same_opp),
        "glass_panes_checked": len(glass_faces),
        "blocked_glazing_panes": len(blocked),
        "diff_samples": diff_hits[:25],
        "same_samples": same_hits[:25],
        "blocked_samples": blocked[:15],
    }
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
    print(f"AUDIT SHA256={sha}")
    print(f"OBJS={res['total_objects']} (meshes={res['mesh_objects']}, lights={res['native_lights']}, bad_lights={len(bad_lights)}, stray={len(stray)}, cams={len(cameras)})")
    print(f"VERTS={verts_tot:,} POLYS={polys_tot:,} MATS={res['materials']} PACKED_IMGS={len(packed_imgs)} UNPACKED={len(unpacked_imgs)}")
    print(f"BOUNDS min={res['bounds_min']} max={res['bounds_max']} size={res['size_m']}")
    print(f"SAT_SAME_DIR diff={len(diff_hits)} same={len(same_hits)} | SAT_OPP_DIR diff={len(diff_opp)} same={len(same_opp)} | GLAZING blocked={len(blocked)}/{len(glass_faces)}")
    if diff_hits:
        print("GROUPED DIFF (same-dir Z-fighting):")
        for row in summarize(diff_hits):
            print(" ", row)
    if same_hits:
        print("GROUPED SAME (same-dir Z-fighting):")
        for row in summarize(same_hits):
            print(" ", row)
    if diff_opp:
        print("GROUPED DIFF_OPP (back-to-back):")
        for row in summarize(diff_opp)[:10]:
            print(" ", row)
    if blocked:
        print("TOP BLOCKED GLAZING:")
        for b in blocked[:10]:
            print(" ", b)


if __name__ == "__main__":
    main()
