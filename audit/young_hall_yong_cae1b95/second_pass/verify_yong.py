"""Strict Reopened Geometry, SAT Coplanar, Glazing & Portability Verifier for Ernest C. Young Hall (YONG)."""
import os
import sys
import json
import math
import hashlib
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv
args = argv[argv.index("--") + 1:] if "--" in argv else []
BLEND_REL = args[0] if len(args) > 0 else "modular/buildings/massing_young_hall_yong_cae1b95.blend"
OUT_JSON  = args[1] if len(args) > 1 else "audit/massing_young_hall_yong_cae1b95/second_pass/revision_r01/verify_r01.json"

with open(BLEND_REL, "rb") as f:
    asset_sha = hashlib.sha256(f.read()).hexdigest()

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_REL))
sc = bpy.context.scene
exp_col = "Asset_massing_young_hall_yong_cae1b95"
col = bpy.data.collections.get(exp_col)
col_objs = set(col.all_objects) if col else set()
leaked = [o.name for o in sc.objects if o not in col_objs]

meshes  = [o for o in col_objs if o.type == 'MESH']
lights  = [o for o in col_objs if o.type == 'LIGHT']
empties = [o for o in col_objs if o.type == 'EMPTY']
cams    = [o for o in bpy.data.objects if o.type == 'CAMERA']

bad_lights = [o.name for o in lights if (o.visible_camera or o.visible_glossy or o.visible_transmission)]
packed_imgs, unpacked_imgs = [], []
for img in bpy.data.images:
    if img.name in ("Render Result", "Viewer Node"):
        continue
    if img.packed_file is not None:
        packed_imgs.append(img.name)
    else:
        unpacked_imgs.append({"name": img.name, "filepath": img.filepath})
ext_libs  = [lib.filepath for lib in bpy.data.libraries]
ext_fonts = [ft.filepath for ft in bpy.data.fonts if ft.filepath and ft.filepath != "<builtin>" and ft.packed_file is None]

# Bounds & poly counts
bmin = [1e9, 1e9, 1e9]
bmax = [-1e9, -1e9, -1e9]
total_verts = total_faces = 0
for o in meshes:
    me = o.data; mw = o.matrix_world
    total_verts += len(me.vertices)
    total_faces += len(me.polygons)
    for v in me.vertices:
        p = mw @ v.co
        for i in range(3):
            if p[i] < bmin[i]: bmin[i] = p[i]
            if p[i] > bmax[i]: bmax[i] = p[i]

# Exact native polygon-level 2D-clipped SAT check (<= 6.0 mm, area >= 0.004 m2)
def clip_poly(subj, clip):
    def inside(p, a, b): return (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0]) >= -1e-9
    def inter(p1, p2, a, b):
        dc = (a[0]-b[0], a[1]-b[1]); dp = (p1[0]-p2[0], p1[1]-p2[1])
        n1 = a[0]*b[1]-a[1]*b[0]; n2 = p1[0]*p2[1]-p1[1]*p2[0]
        den = dc[0]*dp[1]-dc[1]*dp[0]
        if abs(den) < 1e-12: return p1
        return ((n1*dp[0]-n2*dc[0])/den, (n1*dp[1]-n2*dc[1])/den)
    out = list(subj)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i+1)%len(clip)]
        inp = out; out = []
        if not inp: break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b): out.append(inter(s, e, a, b))
                out.append(e)
            elif inside(s, a, b): out.append(inter(s, e, a, b))
            s = e
    return out

def area2d(pts):
    if len(pts) < 3: return 0.0
    return 0.5 * sum(pts[i][0]*pts[(i+1)%len(pts)][1] - pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts)))

faces = []
for o in meshes:
    me = o.data; mw = o.matrix_world
    nm = mw.to_3x3().inverted_safe().transposed()
    mats = [m.name if m else "NONE" for m in me.materials]
    for p in me.polygons:
        if p.area < 0.004:
            continue
        mat = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        pts = [mw @ me.vertices[vi].co for vi in p.vertices]
        n = (nm @ p.normal).normalized()
        xs = [q.x for q in pts]; ys = [q.y for q in pts]; zs = [q.z for q in pts]
        faces.append((o.name, mat, n, pts, mw @ p.center, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))))

grid = {}
CELL = 2.0
for idx, f in enumerate(faces):
    b = f[5]
    for ix in range(math.floor(b[0]/CELL), math.floor(b[1]/CELL)+1):
        for iy in range(math.floor(b[2]/CELL), math.floor(b[3]/CELL)+1):
            for iz in range(math.floor(b[4]/CELL), math.floor(b[5]/CELL)+1):
                grid.setdefault((ix, iy, iz), []).append(idx)

seen = set()
sat_diff = []
sat_same = []
for bkt in grid.values():
    nb = len(bkt)
    if nb < 2:
        continue
    for i in range(nb):
        ia = bkt[i]; fa = faces[ia]; ba = fa[5]
        for j in range(i + 1, nb):
            ib = bkt[j]
            k = (ia, ib) if ia < ib else (ib, ia)
            if k in seen: continue
            seen.add(k)
            fb = faces[ib]; bb = fb[5]
            if ba[1]+0.007 < bb[0] or bb[1]+0.007 < ba[0]: continue
            if ba[3]+0.007 < bb[2] or bb[3]+0.007 < ba[2]: continue
            if ba[5]+0.007 < bb[4] or bb[5]+0.007 < ba[4]: continue
            if fa[2].dot(fb[2]) < 0.99: continue
            pd = abs(fa[2].dot(fb[4] - fa[4]))
            if pd > 0.006: continue
            up = Vector((0, 0, 1)) if abs(fa[2].z) < 0.9 else Vector((1, 0, 0))
            u = fa[2].cross(up).normalized(); v = fa[2].cross(u).normalized()
            pa = [(q.dot(u), q.dot(v)) for q in fa[3]]
            pb = [(q.dot(u), q.dot(v)) for q in fb[3]]
            if area2d(pa) < 0: pa.reverse()
            if area2d(pb) < 0: pb.reverse()
            ar = abs(area2d(clip_poly(pa, pb)))
            if ar >= 0.004:
                rec = {
                    "a": f"{fa[0]}:{fa[1]}", "b": f"{fb[0]}:{fb[1]}",
                    "plane_dist_mm": round(pd * 1000.0, 2), "area_m2": round(ar, 4),
                    "center": [round(x, 3) for x in (0.5*(fa[4]+fb[4]))],
                    "n": [round(x, 2) for x in fa[2]],
                }
                if fa[1] != fb[1]:
                    sat_diff.append(rec)
                else:
                    sat_same.append(rec)

# Strict 4-quadrant 0.45 m blocked exterior glazing check against ALL opaque non-glass meshes!
opaque_verts, opaque_polys, opaque_meta = [], [], []
for o in meshes:
    me = o.data; mw = o.matrix_world
    mats = [m.name if m else "NONE" for m in me.materials]
    base = len(opaque_verts)
    for v in me.vertices:
        opaque_verts.append(mw @ v.co)
    for p in me.polygons:
        mn = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        if "Glass" in mn:
            continue
        vs = [base + vi for vi in p.vertices]
        for ti in range(1, len(vs) - 1):
            opaque_polys.append((vs[0], vs[ti], vs[ti+1]))
            opaque_meta.append(f"{o.name}:{mn}")
bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)

glass_checked = 0
blocked_glass = []
for o in meshes:
    me = o.data; mw = o.matrix_world
    nm = mw.to_3x3().inverted_safe().transposed()
    mats = [m.name if m else "NONE" for m in me.materials]
    for p in me.polygons:
        mn = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        if mn != "YONG_Glass_Vision":
            continue
        glass_checked += 1
        pts = [mw @ me.vertices[vi].co for vi in p.vertices]
        c = mw @ p.center
        n = (nm @ p.normal).normalized()
        # Test 4 quadrant points (35% toward each corner) + center raycast inward (-n) up to 0.45 m!
        hits = 0
        hit_info = None
        sample_pts = [c + 0.35*(q - c) for q in pts[:4]] + [c]
        for sp in sample_pts:
            loc, _, fidx, dist = bvh.ray_cast(sp - n * 0.015, -n, 0.45)
            if loc is not None and dist < 0.44:
                hits += 1
                if hit_info is None:
                    hit_info = (opaque_meta[fidx], round(dist, 3))
        if hits >= 2:
            blocked_glass.append({
                "center": [round(x, 3) for x in c], "n": [round(x, 2) for x in n],
                "hits": hits, "blocker": hit_info[0], "dist_m": hit_info[1]
            })

res = {
    "asset_path": BLEND_REL,
    "asset_sha256": asset_sha,
    "scene_name": sc.name,
    "collection_found": col is not None,
    "objects_in_collection": len(col_objs),
    "mesh_count": len(meshes),
    "light_count": len(lights),
    "empty_count": len(empties),
    "camera_count": len(cams),
    "objects_outside_collection": len(leaked),
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_local_m": {
        "x": [round(bmin[0], 3), round(bmax[0], 3)],
        "y": [round(bmin[1], 3), round(bmax[1], 3)],
        "z": [round(bmin[2], 3), round(bmax[2], 3)],
    },
    "packed_images": packed_imgs,
    "unpacked_external_images": unpacked_imgs,
    "external_libraries": ext_libs,
    "external_fonts": ext_fonts,
    "bad_lights": bad_lights,
    "sat_diff_material_total": len(sat_diff),
    "sat_same_material_total": len(sat_same),
    "sat_diff_samples": sat_diff[:15],
    "sat_same_samples": sat_same[:15],
    "glass_panes_checked": glass_checked,
    "blocked_glass_count": len(blocked_glass),
    "blocked_glass_samples": blocked_glass[:15],
}
os.makedirs(os.path.dirname(os.path.abspath(OUT_JSON)), exist_ok=True)
with open(OUT_JSON, "w") as f:
    json.dump(res, f, indent=2)

print("VERIFY_YONG=" + json.dumps({k: res[k] for k in (
    "asset_sha256", "objects_in_collection", "mesh_count", "light_count", "total_verts", "total_faces",
    "bounds_local_m", "sat_diff_material_total", "sat_same_material_total", "glass_panes_checked",
    "blocked_glass_count", "bad_lights", "unpacked_external_images", "external_fonts", "objects_outside_collection"
)}), flush=True)
from collections import Counter
if sat_diff:
    print("  DIFF_SAT_COUNTS:", Counter((s["a"], s["b"]) for s in sat_diff).most_common(12), flush=True)
    for s in sat_diff[:10]: print("  DIFF_SAT:", s, flush=True)
if sat_same:
    print("  SAME_SAT_COUNTS:", Counter((s["a"], s["b"]) for s in sat_same).most_common(12), flush=True)
    for s in sat_same[:10]: print("  SAME_SAT:", s, flush=True)
if blocked_glass:
    print("  BLOCKED_COUNTS:", Counter(b["blocker"] for b in blocked_glass).most_common(12), flush=True)
    for b in blocked_glass[:10]: print("  BLOCKED_GLZ:", b, flush=True)
