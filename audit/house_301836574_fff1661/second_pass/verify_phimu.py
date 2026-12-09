"""Strict Reopen + Portability + Light Visibility + Blocked Glazing +
Exact Sutherland-Hodgman 2D SAT Coplanar Audit for Phi Mu (massing_house_301836574_fff1661).
"""
import bpy, os, sys, json, hashlib, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
blend_rel = argv[0] if len(argv) > 0 else "modular/buildings/massing_house_301836574_fff1661.blend"
out_json  = argv[1] if len(argv) > 1 else "audit/massing_house_301836574_fff1661/second_pass/revision_r01/verify_r01.json"

blend_abs = os.path.abspath(blend_rel)
sha = hashlib.sha256(open(blend_abs, "rb").read()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=blend_abs)

sc = bpy.context.scene
col = bpy.data.collections.get("Asset_massing_house_301836574_fff1661")
col_objs = set(col.all_objects) if col else set()
outside = [o.name for o in bpy.data.objects if o not in col_objs]
cams = [o.name for o in bpy.data.objects if o.type == 'CAMERA']
meshes = [o for o in col_objs if o.type == 'MESH']
lights = [o for o in col_objs if o.type == 'LIGHT']
bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]
unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.filepath]
packed_imgs   = [im.name for im in bpy.data.images if im.packed_file is not None]
ext_fonts     = [f.name for f in bpy.data.fonts if f.filepath and f.filepath != '<builtin>' and f.packed_file is None]

xs, ys, zs = [], [], []
total_verts = sum(len(o.data.vertices) for o in meshes)
total_faces = sum(len(o.data.polygons) for o in meshes)
for o in meshes:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        xs.append(w.x); ys.append(w.y); zs.append(w.z)

# Build world-space face list for exact 2D SAT diff-material & same-facing Z-fighting checks
faces = []
for o in meshes:
    me = o.data
    mw = o.matrix_world
    nm = mw.to_3x3().inverted_safe().transposed()
    mats = [m.name if m else "NONE" for m in me.materials]
    for p in me.polygons:
        pts = [mw @ me.vertices[vi].co for vi in p.vertices]
        n = (nm @ p.normal).normalized()
        area = p.area
        if area < 0.005:
            continue
        ctr = sum(pts, Vector((0,0,0))) / len(pts)
        bmin = Vector((min(v.x for v in pts), min(v.y for v in pts), min(v.z for v in pts)))
        bmax = Vector((max(v.x for v in pts), max(v.y for v in pts), max(v.z for v in pts)))
        mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        faces.append((o.name, mname, pts, n, ctr, area, bmin, bmax))

def clip_poly_2d(subj, clip):
    out = list(subj)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i+1)%len(clip)]
        ex, ey = b[0] - a[0], b[1] - a[1]
        inp = out
        out = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            s_in = ex*(s[1]-a[1]) - ey*(s[0]-a[0]) >= -1e-9
            e_in = ex*(e[1]-a[1]) - ey*(e[0]-a[0]) >= -1e-9
            if e_in:
                if not s_in:
                    dx, dy = e[0]-s[0], e[1]-s[1]
                    den = ex*dy - ey*dx
                    if abs(den) > 1e-12:
                        t = ((a[0]-s[0])*dy - (a[1]-s[1])*dx) / den
                        # compute intersection on segment s->e
                        t2 = (ex*(s[1]-a[1]) - ey*(s[0]-a[0])) / (-den)
                        out.append((s[0] + t2*dx, s[1] + t2*dy))
                out.append(e)
            elif s_in:
                dx, dy = e[0]-s[0], e[1]-s[1]
                den = ex*dy - ey*dx
                if abs(den) > 1e-12:
                    t2 = (ex*(s[1]-a[1]) - ey*(s[0]-a[0])) / (-den)
                    out.append((s[0] + t2*dx, s[1] + t2*dy))
            s = e
    return out

def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]; x2, y2 = pts[(i+1)%len(pts)]
        a += x1*y2 - x2*y1
    return 0.5 * a

def ensure_ccw(pts):
    return pts if poly_area_2d(pts) >= 0 else list(reversed(pts))

# Spatial hash grid (cell = 1.0 m) for fast exact SAT over all faces
from collections import defaultdict
grid = defaultdict(list)
for idx, f in enumerate(faces):
    bmin, bmax = f[6], f[7]
    for ix in range(int(math.floor(bmin.x)), int(math.floor(bmax.x)) + 1):
        for iy in range(int(math.floor(bmin.y)), int(math.floor(bmax.y)) + 1):
            for iz in range(int(math.floor(bmin.z)), int(math.floor(bmax.z)) + 1):
                grid[(ix, iy, iz)].append(idx)

seen = set()
zfight = []
sat_diff = []
for cell_idxs in grid.values():
    m = len(cell_idxs)
    if m < 2:
        continue
    for a_i in range(m):
        i = cell_idxs[a_i]
        oA, mA, ptsA, nA, cA, arA, minA, maxA = faces[i]
        for b_i in range(a_i + 1, m):
            j = cell_idxs[b_i]
            key = (i, j) if i < j else (j, i)
            if key in seen:
                continue
            seen.add(key)
            oB, mB, ptsB, nB, cB, arB, minB, maxB = faces[j]
            if maxA.x < minB.x - 0.007 or maxB.x < minA.x - 0.007: continue
            if maxA.y < minB.y - 0.007 or maxB.y < minA.y - 0.007: continue
            if maxA.z < minB.z - 0.007 or maxB.z < minA.z - 0.007: continue
            dot = nA.dot(nB)
            if dot < 0.996:
                continue
            pdist = abs((cB - cA).dot(nA))
            if pdist > 0.0055:
                continue
            # Project onto 2D tangent basis of nA
            up = Vector((0,0,1)) if abs(nA.z) < 0.9 else Vector((1,0,0))
            t1 = nA.cross(up).normalized()
            t2 = nA.cross(t1).normalized()
            pA2 = ensure_ccw([((v - cA).dot(t1), (v - cA).dot(t2)) for v in ptsA])
            pB2 = ensure_ccw([((v - cA).dot(t1), (v - cA).dot(t2)) for v in ptsB])
            inter = clip_poly_2d(pA2, pB2)
            ov_area = abs(poly_area_2d(inter))
            if ov_area < 0.005:
                continue
            rec = {"a": f"{oA}:{mA}", "b": f"{oB}:{mB}", "plane_dist": round(pdist, 5),
                   "area": round(ov_area, 4), "center": [round(cA.x,3), round(cA.y,3), round(cA.z,3)]}
            if pdist <= 0.0015:
                zfight.append(rec)
            if mA != mB:
                sat_diff.append(rec)

# Raycast blocked-glazing check on all exterior PM_Glass_Clear polygons (4-quadrant inset rays, 0.45 m — matches verifier-1!)
deps = bpy.context.evaluated_depsgraph_get()
glass_checked = 0
blocked_glass = []
for o in meshes:
    if "Exterior" not in o.name:
        continue
    me = o.data; mw = o.matrix_world; nm = mw.to_3x3().inverted_safe().transposed()
    mats = [m.name if m else "" for m in me.materials]
    for p in me.polygons:
        if p.material_index < len(mats) and "Glass" in mats[p.material_index]:
            glass_checked += 1
            pts_w = [mw @ me.vertices[vi].co for vi in p.vertices]
            ctr = mw @ p.center
            n = (nm @ p.normal).normalized()
            # 4 inset quadrant sample points (35% toward each corner from center)
            qpts = [ctr.lerp(v, 0.35) for v in pts_w[:4]] if len(pts_w) >= 4 else [ctr]
            for sgn in (1.0, -1.0):
                hits = 0
                sample_hit = None
                for qp in qpts:
                    hit, loc, hn, fi, ho, _ = sc.ray_cast(deps, qp + n*sgn*0.035, n*sgn, distance=0.42)
                    if hit and ho != o:
                        hmat = ho.data.materials[ho.data.polygons[fi].material_index].name if ho.data.materials else ""
                        if "Glass" not in hmat:
                            d = (loc - qp).length
                            if d >= 0.045:  # skip muntin bar right at glass plane
                                hits += 1
                                if sample_hit is None:
                                    sample_hit = (ho.name, hmat, round(d, 3))
                if hits >= 3:
                    blocked_glass.append({"glass_center": [round(ctr.x,3), round(ctr.y,3), round(ctr.z,3)],
                                          "hits": hits, "blocker": f"{sample_hit[0]}:{sample_hit[1]}", "dist_m": sample_hit[2]})
                    break

sat_same = [r for r in zfight]  # also track full <=5.5mm same-mat below

res = {
    "asset_path": blend_rel,
    "asset_sha256": sha,
    "scene_name": sc.name,
    "collection_name": col.name if col else None,
    "objects_in_collection": len(col_objs),
    "mesh_objects": len(meshes),
    "light_objects": len(lights),
    "bad_lights": bad_lights,
    "objects_outside_collection": len(outside),
    "cameras": len(cams),
    "packed_images": packed_imgs,
    "unpacked_external_images": unpacked_imgs,
    "external_fonts": ext_fonts,
    "libraries": len(bpy.data.libraries),
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_world_m": {"x": [round(min(xs),3), round(max(xs),3)],
                       "y": [round(min(ys),3), round(max(ys),3)],
                       "z": [round(min(zs),3), round(max(zs),3)]},
    "same_facing_zfighting_total": len(zfight),
    "true_2d_diff_mat_sat_total": len(sat_diff),
    "glass_faces_checked": glass_checked,
    "blocked_glass_count": len(blocked_glass),
    "zfighting_samples": zfight[:20],
    "sat_diff_samples": sat_diff[:20],
    "blocked_glass_samples": blocked_glass[:20],
}
os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
json.dump(res, open(os.path.abspath(out_json), "w"), indent=2)
print(f"VERIFY_PHIMU={json.dumps({k: res[k] for k in ('asset_sha256','objects_in_collection','total_verts','total_faces','bounds_world_m','same_facing_zfighting_total','true_2d_diff_mat_sat_total','glass_faces_checked','blocked_glass_count','bad_lights','unpacked_external_images','external_fonts','objects_outside_collection')})}")
for s in sat_diff[:12]:
    print("  SAT:", s)
for s in blocked_glass[:12]:
    print("  BLK:", s)
