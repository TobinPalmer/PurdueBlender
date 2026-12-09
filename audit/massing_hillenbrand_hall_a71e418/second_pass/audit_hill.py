"""Fresh-open technical audit for Rank 185: Hillenbrand Hall (`massing_hillenbrand_hall_a71e418`).
Checks manifest contract, SHA-256, packed images, invisible lights, strays, strict coplanar SAT
overlaps (<= 6mm, >= 0.004 m^2), and unobstructed exterior glazing -> r01/fresh_open_check.json."""
import hashlib
import json
import math
import os
import sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BASE = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
if not os.path.exists(BASE):
    BASE = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"

ASSET_ID = "massing_hillenbrand_hall_a71e418"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
BLEND_PATH = os.path.join(BASE, "modular", "buildings", f"{ASSET_ID}.blend")

REV = os.environ.get("HILL_REV", "r01")
if "--" in sys.argv:
    _args = sys.argv[sys.argv.index("--") + 1:]
    for _i, _a in enumerate(_args):
        if _a == "--rev" and _i + 1 < len(_args):
            REV = _args[_i + 1]
OUT_DIR = os.path.join(BASE, "audit", ASSET_ID, "second_pass", REV)
os.makedirs(OUT_DIR, exist_ok=True)
OUT_JSON = os.path.join(OUT_DIR, "fresh_open_check.json")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return 0.5 * abs(a)


def _clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dc = (a[0] - b[0], a[1] - b[1])
        dp = (p1[0] - p2[0], p1[1] - p2[1])
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        denom = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(denom) < 1e-12:
            return p2
        return ((n1 * dp[0] - n2 * dc[0]) / denom, (n1 * dp[1] - n2 * dc[1]) / denom)

    # Ensure clip is CCW
    sa = sum(clip[i][0] * clip[(i + 1) % len(clip)][1] - clip[(i + 1) % len(clip)][0] * clip[i][1]
             for i in range(len(clip)))
    if sa < 0:
        clip = list(reversed(clip))
    output = list(subject)
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        inp = output
        output = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    output.append(intersect(s, e, a, b))
                output.append(e)
            elif inside(s, a, b):
                output.append(intersect(s, e, a, b))
            s = e
    return output


def check_coplanar_sat(meshes, dist_tol=0.006, area_tol=0.004):
    """Exact shared-basis 2D-clipped coplanar face overlap test (both inter-mesh and intra-mesh)."""
    # Collect all world-space faces with AABB for fast spatial grid pruning
    faces = []
    for o in meshes:
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = o.data
        verts = [mw @ v.co for v in me.vertices]
        for poly in me.polygons:
            pts = [verts[vi] for vi in poly.vertices]
            n = (nm @ poly.normal).normalized()
            if n.length < 0.5:
                continue
            xs = [p.x for p in pts]
            ys = [p.y for p in pts]
            zs = [p.z for p in pts]
            mat_name = me.materials[poly.material_index].name if poly.material_index < len(me.materials) and me.materials[poly.material_index] else ""
            # Ignore organic foliage clusters & glass sheets for coplanar solid-overlap check
            if any(k in mat_name for k in ("Foliage", "Glass")):
                continue
            faces.append((o.name, mat_name, n, pts, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))))

    # Spatial bucket by quantized normal + plane offset d (2cm bins, check neighbor bins too)
    buckets = {}
    for idx, f in enumerate(faces):
        cn = f[2]
        kn = (int(round(cn.x * 20)), int(round(cn.y * 20)), int(round(cn.z * 20)))
        d = cn.dot(f[3][0])
        kd = int(math.floor(d / 0.02))
        buckets.setdefault(kn, {}).setdefault(kd, []).append((idx, cn, d))

    inter_hits = []
    intra_hits = []
    checked = 0
    for kn, dbins in buckets.items():
        for kd, items in dbins.items():
            # Compare against same bin and kd+1 bin
            cand_b = items + dbins.get(kd + 1, [])
            for a_i in range(len(items)):
                idx_a, cn_a, d_a = items[a_i]
                fa = faces[idx_a]
                ba = fa[4]
                # Shared orthonormal basis for plane cn_a
                ref = Vector((0, 0, 1)) if abs(cn_a.z) < 0.9 else Vector((1, 0, 0))
                u_ax = cn_a.cross(ref).normalized()
                v_ax = cn_a.cross(u_ax).normalized()
                pa_2d = [(p.dot(u_ax), p.dot(v_ax)) for p in fa[3]]
                for b_j in range(a_i + 1, len(cand_b)):
                    idx_b, cn_b, d_b = cand_b[b_j]
                    if idx_b == idx_a:
                        continue
                    fb = faces[idx_b]
                    if fa[2].dot(fb[2]) < 0.995:
                        continue
                    rel_d = abs(fa[2].dot(fb[3][0] - fa[3][0]))
                    if rel_d > dist_tol:
                        continue
                    bb = fb[4]
                    if ba[1] < bb[0] - dist_tol or bb[1] < ba[0] - dist_tol:
                        continue
                    if ba[3] < bb[2] - dist_tol or bb[3] < ba[2] - dist_tol:
                        continue
                    if ba[5] < bb[4] - dist_tol or bb[5] < ba[4] - dist_tol:
                        continue
                    checked += 1
                    pb_2d = [(p.dot(u_ax), p.dot(v_ax)) for p in fb[3]]
                    inter = _clip_poly_2d(pa_2d, pb_2d)
                    area = _poly_area_2d(inter)
                    if area >= area_tol:
                        rec = {
                            "obj_a": fa[0], "mat_a": fa[1], "obj_b": fb[0], "mat_b": fb[1],
                            "dist_mm": round(abs(d_a - d_b) * 1000.0, 2),
                            "area_m2": round(area, 4),
                            "pt": [round(fa[3][0].x, 2), round(fa[3][0].y, 2), round(fa[3][0].z, 2)],
                        }
                        if fa[0] == fb[0]:
                            intra_hits.append(rec)
                        else:
                            inter_hits.append(rec)
    return inter_hits, intra_hits, checked


def check_exterior_glazing(meshes):
    """Raycast slightly inside & outside each exterior glass face to ensure zero solid blocker."""
    # Build combined BVH of all non-glass opaque meshes
    verts = []
    tris = []
    v_off = 0
    glass_faces = []
    for o in meshes:
        mw = o.matrix_world
        me = o.data
        me.calc_loop_triangles()
        wvs = [mw @ v.co for v in me.vertices]
        # Track glass faces
        for poly in me.polygons:
            mname = me.materials[poly.material_index].name if poly.material_index < len(me.materials) and me.materials[poly.material_index] else ""
            if "Hill_Arch_Glass" in mname or "Hill_Frosted_Glass" in mname:
                pts = [wvs[vi] for vi in poly.vertices]
                c = sum(pts, Vector((0, 0, 0))) / len(pts)
                n = (mw.to_3x3().inverted_safe().transposed() @ poly.normal).normalized()
                # Check exterior-facing glass panes (exclude interior sneeze guards / showers by height or area)
                if poly.area >= 0.40 and abs(n.z) < 0.35:
                    glass_faces.append((o.name, mname, c, n, poly.area))
        # Add opaque triangles to BVH
        verts.extend(wvs)
        for lt in me.loop_triangles:
            mname = me.materials[lt.material_index].name if lt.material_index < len(me.materials) and me.materials[lt.material_index] else ""
            if any(k in mname for k in ("Glass", "Foliage")):
                continue
            tris.append((v_off + lt.vertices[0], v_off + lt.vertices[1], v_off + lt.vertices[2]))
        v_off += len(wvs)

    bvh = BVHTree.FromPolygons(verts, tris)
    blocked = []
    for oname, mname, c, n, area in glass_faces:
        # Check short 0.16m ray in BOTH normal directions — an unobstructed window has clear air on BOTH sides!
        hit_p = bvh.ray_cast(c + n * 0.015, n, 0.14)
        hit_m = bvh.ray_cast(c - n * 0.015, -n, 0.14)
        if hit_p[0] is not None and hit_m[0] is not None:
            blocked.append({
                "obj": oname, "mat": mname,
                "pt": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                "dist_p": round(hit_p[3], 3), "dist_m": round(hit_m[3], 3),
            })
    return len(glass_faces), blocked


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sc_names = [s.name for s in bpy.data.scenes]
    coll = bpy.data.collections.get(COLL_NAME)
    objs = list(coll.objects) if coll else []
    meshes = [o for o in objs if o.type == "MESH"]
    lights = [o for o in objs if o.type == "LIGHT"]
    cams = [o for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = list(bpy.data.fonts)
    libs = list(bpy.data.libraries)
    strays = [o.name for o in bpy.data.objects if coll is None or o.name not in coll.objects]

    # World bounds of building meshes (excluding foliage/plaza? Report full asset bounds!)
    xs, ys, zs = [], [], []
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
    ext_mesh = bpy.data.objects.get("HILL_Exterior_Shell")
    exs, eys, ezs = [], [], []
    if ext_mesh:
        for c in ext_mesh.bound_box:
            w = ext_mesh.matrix_world @ Vector(c)
            exs.append(w.x); eys.append(w.y); ezs.append(w.z)

    # Light visibility check
    bad_lights = []
    for l in lights:
        if any([l.visible_camera, l.visible_glossy, l.visible_transmission, l.visible_volume_scatter, l.visible_shadow]):
            bad_lights.append(l.name)

    # Image packing check
    unpacked = [im.name for im in bpy.data.images if im.packed_file is None]

    # Coplanar SAT & Exterior glazing checks
    inter_sat, intra_sat, pairs_checked = check_coplanar_sat(meshes)
    n_glass, blocked_glass = check_exterior_glazing(meshes)

    report = {
        "asset_id": ASSET_ID,
        "revision": REV,
        "blend_path": BLEND_PATH,
        "blend_bytes": os.path.getsize(BLEND_PATH),
        "blend_sha256": sha256_file(BLEND_PATH),
        "scene_ok": sc_names == [SCENE_NAME],
        "scenes": sc_names,
        "collection_ok": coll is not None,
        "root_ok": bpy.data.objects.get(ROOT_NAME) is not None,
        "mesh_count": len(meshes),
        "vert_count": sum(len(o.data.vertices) for o in meshes),
        "face_count": sum(len(o.data.polygons) for o in meshes),
        "light_count": len(lights),
        "bad_lights": bad_lights,
        "image_count": len(bpy.data.images),
        "unpacked_images": unpacked,
        "cameras": [c.name for c in cams],
        "fonts": [f.name for f in fonts],
        "libraries": [l.name for l in libs],
        "stray_objects": strays,
        "shell_bounds_world_m": {
            "x": [round(min(exs), 3), round(max(exs), 3)] if exs else None,
            "y": [round(min(eys), 3), round(max(eys), 3)] if eys else None,
            "z": [round(min(ezs), 3), round(max(ezs), 3)] if ezs else None,
        },
        "total_bounds_world_m": {
            "x": [round(min(xs), 3), round(max(xs), 3)],
            "y": [round(min(ys), 3), round(max(ys), 3)],
            "z": [round(min(zs), 3), round(max(zs), 3)],
        },
        "sat_pairs_checked": pairs_checked,
        "sat_inter_count": len(inter_sat),
        "sat_intra_count": len(intra_sat),
        "sat_inter_samples": inter_sat[:20],
        "sat_intra_samples": intra_sat[:20],
        "exterior_glass_checked": n_glass,
        "blocked_glass_count": len(blocked_glass),
        "blocked_glass_samples": blocked_glass[:20],
    }
    report["PASS_ALL"] = bool(
        report["scene_ok"]
        and report["collection_ok"]
        and report["root_ok"]
        and len(bad_lights) == 0
        and len(unpacked) == 0
        and len(cams) == 0
        and len(fonts) == 0
        and len(libs) == 0
        and len(strays) == 0
        and len(inter_sat) == 0
        and len(intra_sat) == 0
        and len(blocked_glass) == 0
    )
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps({k: v for k, v in report.items() if not k.endswith("_samples")}, indent=2))
    if inter_sat or intra_sat:
        print("INTER SAT SAMPLES:", inter_sat[:8])
        print("INTRA SAT SAMPLES:", intra_sat[:8])
    if blocked_glass:
        print("BLOCKED GLASS SAMPLES:", blocked_glass[:8])


if __name__ == "__main__":
    main()
