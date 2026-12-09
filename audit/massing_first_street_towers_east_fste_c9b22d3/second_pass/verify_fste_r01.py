"""
Strict Fresh-Open Asset Verification, 6.2mm 2D-Clipped SAT Overlap Audit & Exterior Glazing Audit
for Rank 163: First Street Towers, East / FSTE (massing_first_street_towers_east_fste_c9b22d3)
"""
import bpy
import bmesh
import hashlib
import json
import math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_first_street_towers_east_fste_c9b22d3"
EXPECTED_SCENE = f"Building_{ASSET_ID}"
EXPECTED_COLL = f"Asset_{ASSET_ID}"
REPO_ROOT = Path(__file__).resolve().parents[3]
BLEND_PATH = REPO_ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"
OUT_JSON = Path(__file__).resolve().parent / "r01" / "fresh_open_check.json"


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return 0.5 * abs(a)


def clip_poly_2d(subject, clip):
    """Sutherland-Hodgman 2D convex polygon clipping."""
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

    # Ensure clip polygon is CCW
    sa = sum(clip[i][0] * clip[(i + 1) % len(clip)][1] - clip[(i + 1) % len(clip)][0] * clip[i][1] for i in range(len(clip)))
    if sa < 0:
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


def run_check():
    sha = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))

    scene = bpy.context.scene
    coll = bpy.data.collections.get(EXPECTED_COLL)
    coll_objs = set(coll.all_objects) if coll else set()
    leaked = [o.name for o in bpy.data.objects if o not in coll_objs]
    cameras = [c.name for c in bpy.data.cameras]
    fonts = [f.name for f in bpy.data.fonts]
    packed_imgs = sum(1 for im in bpy.data.images if im.packed_file is not None)
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.source != "GENERATED"]
    ext_libs = len(bpy.data.libraries)

    lights = [o for o in coll_objs if o.type == "LIGHT"]
    bad_lights = [
        o.name for o in lights
        if o.visible_camera or o.visible_glossy or o.visible_transmission
    ]

    bmin = [1e9, 1e9, 1e9]
    bmax = [-1e9, -1e9, -1e9]
    mesh_objs = [o for o in coll_objs if o.type == "MESH"]

    # Collect all world faces for strict 6.2mm 2D-clipped SAT coplanar overlap audit & glass obstruction audit
    faces_data = []  # (obj_name, mat_name, n_vec, d_plane, verts_w, bbox_min, bbox_max, center)
    glass_faces = []
    non_glass_verts = []
    non_glass_tris = []
    non_glass_obj_names = []

    for o in mesh_objs:
        mw = o.matrix_world
        me = o.data
        mats = [m.name if m else "None" for m in me.materials]
        verts_w = [mw @ v.co for v in me.vertices]
        for v in verts_w:
            for i in range(3):
                if v[i] < bmin[i]: bmin[i] = v[i]
                if v[i] > bmax[i]: bmax[i] = v[i]

        base_v = len(non_glass_verts)
        is_glass_obj = ("Glazing" in o.name)
        if not is_glass_obj:
            non_glass_verts.extend(verts_w)

        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else "None"
            pts = [verts_w[vi] for vi in p.vertices]
            if len(pts) < 3:
                continue
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            if n.length < 1e-7:
                continue
            n.normalize()
            d = n.dot(pts[0])
            xs = [v.x for v in pts]; ys = [v.y for v in pts]; zs = [v.z for v in pts]
            fmin = (min(xs), min(ys), min(zs))
            fmax = (max(xs), max(ys), max(zs))
            ctr = sum(pts, Vector((0, 0, 0))) / len(pts)

            if mname in ("FSTE_Glass_Exterior", "FSTE_Glass_EntryPortal"):
                glass_faces.append((o.name, mname, n, pts, ctr))
            else:
                if not is_glass_obj:
                    for k in range(1, len(p.vertices) - 1):
                        non_glass_tris.append((base_v + p.vertices[0], base_v + p.vertices[k], base_v + p.vertices[k + 1]))
                        non_glass_obj_names.append((o.name, mname))

            # Skip tiny botanical leaves/small round detail faces from planar SAT bucket
            if mname in ("FSTE_Foliage_Boxwood", "FSTE_Foliage_Olive", "FSTE_Foliage_Bright", "FSTE_Foliage_Marigold"):
                continue
            faces_data.append((o.name, mname, n, d, pts, fmin, fmax, ctr))

    # --- 1. STRICT 6.2 mm COPLANAR 2D-CLIPPED POLYGON SAT OVERLAP CHECK ---
    # Spatial hash by quantized normal direction (unsigned) + plane offset bucket!
    TOL_DIST = 0.0062
    TOL_AREA = 0.0025
    buckets: dict[tuple[int, int, int, int], list[int]] = {}
    for idx, (_, _, n, d, _, _, _, _) in enumerate(faces_data):
        # Canonicalize normal sign so parallel opposing/same normals land in same bucket
        nx, ny, nz = n.x, n.y, n.z
        if (nx < -0.001) or (abs(nx) <= 0.001 and ny < -0.001) or (abs(nx) <= 0.001 and abs(ny) <= 0.001 and nz < 0):
            nx, ny, nz, d_c = -nx, -ny, -nz, -d
        else:
            d_c = d
        qn = (int(round(nx * 20)), int(round(ny * 20)), int(round(nz * 20)))
        qd = int(math.floor(d_c / 0.02))
        for dd in (qd - 1, qd, qd + 1):
            buckets.setdefault((*qn, dd), []).append(idx)

    seen_pairs = set()
    diff_overlaps = 0
    same_overlaps = 0
    diff_samples = []
    same_samples = []

    for indices in buckets.values():
        m = len(indices)
        if m < 2:
            continue
        for a_i in range(m):
            i = indices[a_i]
            on1, m1, n1, d1, pts1, min1, max1, ctr1 = faces_data[i]
            for b_i in range(a_i + 1, m):
                j = indices[b_i]
                pair = (i, j) if i < j else (j, i)
                if pair in seen_pairs:
                    continue
                on2, m2, n2, d2, pts2, min2, max2, ctr2 = faces_data[j]
                # Fast AABB reject
                if (max1[0] + TOL_DIST < min2[0] or max2[0] + TOL_DIST < min1[0] or
                    max1[1] + TOL_DIST < min2[1] or max2[1] + TOL_DIST < min1[1] or
                    max1[2] + TOL_DIST < min2[2] or max2[2] + TOL_DIST < min1[2]):
                    continue
                dot = n1.dot(n2)
                if dot < 0.996:
                    continue
                # Plane-to-plane distance check
                dist = abs(n1.dot(ctr2) - d1)
                if dist > TOL_DIST:
                    continue
                seen_pairs.add(pair)
                # Project both polygons onto 2D plane basis of n1 and clip!
                ref = Vector((0, 0, 1)) if abs(n1.z) < 0.9 else Vector((1, 0, 0))
                u_ax = n1.cross(ref).normalized()
                v_ax = n1.cross(u_ax).normalized()
                p1_2d = [(v.dot(u_ax), v.dot(v_ax)) for v in pts1]
                p2_2d = [(v.dot(u_ax), v.dot(v_ax)) for v in pts2]
                clipped = clip_poly_2d(p1_2d, p2_2d)
                area = poly_area_2d(clipped)
                if area > TOL_AREA:
                    info = {
                        "objs": [on1, on2], "mats": [m1, m2],
                        "dist_mm": round(dist * 1000.0, 2),
                        "area_m2": round(area, 4),
                        "ctr": [round(0.5 * (ctr1[k] + ctr2[k]), 3) for k in range(3)],
                    }
                    if m1 != m2:
                        diff_overlaps += 1
                        if len(diff_samples) < 25:
                            diff_samples.append(info)
                    else:
                        same_overlaps += 1
                        if len(same_samples) < 25:
                            same_samples.append(info)

    # --- 2. EXTERIOR GLAZING OBSTRUCTION AUDIT ---
    bvh = BVHTree.FromPolygons(non_glass_verts, non_glass_tris)
    blocked_count = 0
    blocked_samples = []
    for (oname, mname, n, pts, ctr) in glass_faces:
        # Shoot inward & outward probe rays from center (ignoring mullions within 0.08m or distant walls > 0.32m)
        hit_out, _, idx_out, dist_out = bvh.ray_cast(ctr + n * 0.015, n, 0.25)
        hit_in,  _, idx_in,  dist_in  = bvh.ray_cast(ctr - n * 0.015, -n, 0.25)
        # Note: mullions sit at d = 0.085..0.140 vs glass at d = 0.165 (outward dist 0.025..0.080),
        # so exclude thin aluminum mullion bars if only hitting mullions at center! Check 4 quadrant centers instead!
        quad_blocked = 0
        hit_info = None
        for q_pt in pts:
            probe = ctr.lerp(q_pt, 0.45)
            ho, _, io, do = bvh.ray_cast(probe + n * 0.015, n, 0.25)
            hi, _, ii, di = bvh.ray_cast(probe - n * 0.015, -n, 0.25)
            if ho is not None and non_glass_obj_names[io][1] not in ("FSTE_Window_CreamAlum", "FSTE_Metal_DarkBronze"):
                quad_blocked += 1
                hit_info = ("out", non_glass_obj_names[io], round(do, 3))
            elif hi is not None and non_glass_obj_names[ii][1] not in ("FSTE_Window_CreamAlum", "FSTE_Metal_DarkBronze"):
                quad_blocked += 1
                hit_info = ("in", non_glass_obj_names[ii], round(di, 3))
        if quad_blocked >= 2:
            blocked_count += 1
            if len(blocked_samples) < 20:
                blocked_samples.append({
                    "glass_ctr": [round(ctr[k], 3) for k in range(3)],
                    "normal": [round(n[k], 2) for k in range(3)],
                    "hit": hit_info,
                })

    result = {
        "sha256": sha,
        "scene": scene.name,
        "collection": coll.name if coll else None,
        "objects_in_collection": len(coll_objs),
        "lights": len(lights),
        "bad_visible_lights": bad_lights,
        "leaked_objects": leaked,
        "cameras": cameras,
        "fonts": fonts,
        "packed_images": packed_imgs,
        "unpacked_images": len(unpacked_imgs),
        "external_libs": ext_libs,
        "bounds_world_min": [round(v, 4) for v in bmin],
        "bounds_world_max": [round(v, 4) for v in bmax],
        "size_m": [round(bmax[i] - bmin[i], 4) for i in range(3)],
        "total_faces": sum(len(o.data.polygons) for o in mesh_objs),
        "diff_mat_coplanar_overlaps": diff_overlaps,
        "same_mat_coplanar_overlaps": same_overlaps,
        "diff_samples": diff_samples,
        "same_samples": same_samples,
        "glass_faces_checked": len(glass_faces),
        "blocked_glass_count": blocked_count,
        "blocked_samples": blocked_samples,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("FRESH_OPEN_CHECK_DONE:", json.dumps({k: v for k, v in result.items() if not k.endswith("_samples")}, indent=2))


if __name__ == "__main__":
    run_check()
