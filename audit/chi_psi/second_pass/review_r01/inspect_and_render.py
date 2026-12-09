import bpy
import bmesh
import json
import math
import hashlib
import os
from collections import defaultdict, deque
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BLEND_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/chi_psi.blend"
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/chi_psi/second_pass/review_r01"
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDERS_DIR, exist_ok=True)

YAW = math.radians(57.740)
EU = Vector((math.cos(YAW), math.sin(YAW), 0.0))
EV = Vector((-math.sin(YAW), math.cos(YAW), 0.0))
EZ = Vector((0.0, 0.0, 1.0))

def uvz_to_world(u, v, z):
    return EU * u + EV * v + EZ * z

def world_to_uvz(p):
    return (p.dot(EU), p.dot(EV), p.z)

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def clip_poly_2d(poly, a, b):
    # Keep points on left side of directed edge a -> b
    out = []
    if not poly:
        return out
    ex, ey = b[0] - a[0], b[1] - a[1]
    def side(p):
        return ex * (p[1] - a[1]) - ey * (p[0] - a[0])
    n = len(poly)
    for i in range(n):
        cur = poly[i]
        nxt = poly[(i + 1) % n]
        sc, sn = side(cur), side(nxt)
        if sc >= -1e-9:
            out.append(cur)
        if (sc > 1e-9 and sn < -1e-9) or (sc < -1e-9 and sn > 1e-9):
            t = sc / (sc - sn)
            out.append((cur[0] + t * (nxt[0] - cur[0]), cur[1] + t * (nxt[1] - cur[1])))
    return out

def tri_overlap_area_2d(t1, t2):
    # Ensure CCW winding for t2
    def area2(p):
        s = 0.0
        for i in range(len(p)):
            j = (i + 1) % len(p)
            s += p[i][0] * p[j][1] - p[j][0] * p[i][1]
        return s
    p1 = list(t1)
    p2 = list(t2)
    if area2(p1) < 0:
        p1.reverse()
    if area2(p2) < 0:
        p2.reverse()
    poly = p1
    for i in range(3):
        poly = clip_poly_2d(poly, p2[i], p2[(i + 1) % 3])
        if len(poly) < 3:
            return 0.0
    return abs(area2(poly)) * 0.5

def run_audit():
    report = {}
    report["blend_path"] = BLEND_PATH
    report["size_bytes"] = os.path.getsize(BLEND_PATH)
    report["sha256"] = sha256_file(BLEND_PATH)

    # Pre-render contract checks
    report["scene_name"] = bpy.context.scene.name
    report["all_scenes"] = [s.name for s in bpy.data.scenes]
    report["collections"] = [c.name for c in bpy.data.collections]
    report["cameras_count"] = len(bpy.data.cameras)
    report["fonts_count"] = len(bpy.data.fonts)
    report["curves_count"] = len(bpy.data.curves)
    report["libraries_count"] = len(bpy.data.libraries)

    massing_leaks = []
    for label, coll in [
        ("object", bpy.data.objects), ("mesh", bpy.data.meshes),
        ("material", bpy.data.materials), ("collection", bpy.data.collections),
        ("scene", bpy.data.scenes), ("image", bpy.data.images),
    ]:
        for d in coll:
            if "massing" in d.name.lower():
                massing_leaks.append(f"{label}:{d.name}")
    report["massing_leaks"] = massing_leaks

    # Images
    packed_imgs, unpacked_imgs, broken_imgs = [], [], []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        if img.packed_file is None:
            unpacked_imgs.append(img.name)
        else:
            packed_imgs.append({"name": img.name, "size": list(img.size), "channels": img.channels})
            if img.size[0] == 0 or img.size[1] == 0:
                broken_imgs.append(img.name)
    report["packed_images_count"] = len(packed_imgs)
    report["packed_images"] = packed_imgs
    report["unpacked_images"] = unpacked_imgs
    report["broken_images"] = broken_imgs

    # Materials
    flat_2node = []
    for mat in bpy.data.materials:
        if not mat.use_nodes or mat.node_tree is None:
            flat_2node.append(mat.name)
        elif len(mat.node_tree.nodes) <= 2:
            flat_2node.append(mat.name)
    report["materials_total"] = len(bpy.data.materials)
    report["flat_2node_materials"] = flat_2node

    # Lights
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    vis_lights = []
    for l in lights:
        if l.visible_camera or l.visible_glossy or l.visible_transmission:
            vis_lights.append({
                "name": l.name,
                "vis_cam": l.visible_camera,
                "vis_gl": l.visible_glossy,
                "vis_tr": l.visible_transmission,
            })
    report["lights_total"] = len(lights)
    report["visible_lights"] = vis_lights

    # Collect mesh geometry
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    report["mesh_objects_count"] = len(mesh_objs)

    all_verts = []
    all_tris = []
    tri_meta = []  # (obj_name, mat_name, normal, d_plane, verts3)
    obj_tris_info = []

    min_xyz = [1e9, 1e9, 1e9]
    max_xyz = [-1e9, -1e9, -1e9]
    total_verts = 0
    total_polys = 0

    # Connected component analysis (normals + floating)
    islands_total = 0
    closed_islands = 0
    inverted_shells = []
    islands_info = []  # (id, obj_name, mat_names, mn, mx, vert_coords, is_ground_touch)

    # Mirrored UV check
    neg_uv_visible = []
    neg_uv_buried = 0

    for obj in mesh_objs:
        me = obj.data
        mw = obj.matrix_world
        total_verts += len(me.vertices)
        total_polys += len(me.polygons)

        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        uv_layer = bm.loops.layers.uv.active

        # World coordinates
        wcoords = [mw @ v.co for v in bm.verts]
        for p in wcoords:
            for k in range(3):
                if p[k] < min_xyz[k]: min_xyz[k] = p[k]
                if p[k] > max_xyz[k]: max_xyz[k] = p[k]

        # Mirrored UV check
        if uv_layer is not None:
            for f in bm.faces:
                loops = f.loops
                if len(loops) < 3:
                    continue
                uvs = [l[uv_layer].uv for l in loops]
                a2 = 0.0
                for i in range(len(uvs)):
                    j = (i + 1) % len(uvs)
                    a2 += uvs[i].x * uvs[j].y - uvs[j].x * uvs[i].y
                if a2 < -1e-6:
                    # Check if ground-buried slab underside
                    n = (mw.to_3x3() @ f.normal).normalized()
                    fc = mw @ f.calc_center_median()
                    if n.z < -0.95 and fc.z <= 0.20:
                        neg_uv_buried += 1
                    else:
                        mat_n = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
                        neg_uv_visible.append({
                            "obj": obj.name, "mat": mat_n, "area2": round(a2, 6),
                            "uvz": [round(x, 3) for x in world_to_uvz(fc)],
                            "n": [round(x, 3) for x in n],
                        })

        # Connected components by vertex adjacency
        visited = [False] * len(bm.verts)
        for v in bm.verts:
            if visited[v.index]:
                continue
            comp_verts = []
            comp_faces = set()
            q = deque([v])
            visited[v.index] = True
            while q:
                cur = q.popleft()
                comp_verts.append(cur.index)
                for e in cur.link_edges:
                    ov = e.other_vert(cur)
                    if not visited[ov.index]:
                        visited[ov.index] = True
                        q.append(ov)
                for f in cur.link_faces:
                    comp_faces.add(f)
            islands_total += 1

            # Check closed manifold (all edges have 2 faces)
            is_closed = len(comp_faces) >= 4
            if is_closed:
                for f in comp_faces:
                    for e in f.edges:
                        if len(e.link_faces) != 2:
                            is_closed = False
                            break
                    if not is_closed:
                        break
            if is_closed:
                closed_islands += 1
                pts = [wcoords[vi] for vi in comp_verts]
                cent = sum(pts, Vector((0, 0, 0))) / len(pts)
                vol = 0.0
                for f in comp_faces:
                    vs = [wcoords[l.vert.index] - cent for l in f.loops]
                    for i in range(1, len(vs) - 1):
                        vol += vs[0].dot(vs[i].cross(vs[i + 1])) / 6.0
                if vol < -1e-7:
                    mats = sorted({me.materials[f.material_index].name for f in comp_faces if 0 <= f.material_index < len(me.materials) and me.materials[f.material_index]})
                    inverted_shells.append({
                        "obj": obj.name, "vol": round(vol, 7), "mats": mats,
                        "uvz": [round(x, 3) for x in world_to_uvz(cent)],
                    })

            pts = [wcoords[vi] for vi in comp_verts]
            mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            mats = sorted({me.materials[f.material_index].name for f in comp_faces if 0 <= f.material_index < len(me.materials) and me.materials[f.material_index]})
            islands_info.append({
                "id": islands_total - 1,
                "obj": obj.name,
                "mats": mats,
                "mn": mn,
                "mx": mx,
                "pts": pts,
                "faces": [
                    [wcoords[l.vert.index] for l in f.loops]
                    for f in comp_faces
                ],
            })

        # Triangulate for global BVH + SAT
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        base_idx = len(all_verts)
        for v in bm.verts:
            all_verts.append(mw @ v.co)
        for f in bm.faces:
            mat_n = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
            idxs = (base_idx + f.verts[0].index, base_idx + f.verts[1].index, base_idx + f.verts[2].index)
            p0, p1, p2 = all_verts[idxs[0]], all_verts[idxs[1]], all_verts[idxs[2]]
            e1 = p1 - p0
            e2 = p2 - p0
            cr = e1.cross(e2)
            area = cr.length * 0.5
            if area < 1e-8:
                continue
            n = cr.normalized()
            all_tris.append(idxs)
            tri_meta.append((obj.name, mat_n, n, n.dot(p0), (p0, p1, p2), area))
        bm.free()

    report["total_verts"] = total_verts
    report["total_polys"] = total_polys
    report["z_min_m"] = round(min_xyz[2], 4)
    report["z_max_m"] = round(max_xyz[2], 4)
    report["bounds_xy_m"] = [round(min_xyz[0], 3), round(min_xyz[1], 3), round(max_xyz[0], 3), round(max_xyz[1], 3)]
    report["islands_total"] = islands_total
    report["closed_islands"] = closed_islands
    report["inverted_closed_shells"] = len(inverted_shells)
    report["inverted_shell_samples"] = inverted_shells[:10]
    report["neg_uv_visible_count"] = len(neg_uv_visible)
    report["neg_uv_buried_count"] = neg_uv_buried
    report["neg_uv_visible_samples"] = neg_uv_visible[:10]

    # Exact BVH SAT coplanar overlap audit (4mm and 6mm, dot >= 0.994, area >= 1e-4 m^2)
    bvh_sat = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True, epsilon=0.0065)
    pairs = bvh_sat.overlap(bvh_sat)
    sat4 = {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []}
    sat6 = {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []}
    seen_pairs = set()
    for i, j in pairs:
        if i >= j:
            continue
        if (i, j) in seen_pairs:
            continue
        seen_pairs.add((i, j))
        o1, m1, n1, d1, v1, a1 = tri_meta[i]
        o2, m2, n2, d2, v2, a2 = tri_meta[j]
        dot = n1.dot(n2)
        if dot < 0.994:
            continue
        # Plane distance
        c2 = (v2[0] + v2[1] + v2[2]) / 3.0
        dist = abs(n1.dot(c2) - d1)
        if dist > 0.006:
            continue
        # Project to 2D on plane of n1
        up = Vector((0, 0, 1)) if abs(n1.z) < 0.9 else Vector((1, 0, 0))
        u_ax = n1.cross(up).normalized()
        v_ax = n1.cross(u_ax).normalized()
        t1_2d = [(p.dot(u_ax), p.dot(v_ax)) for p in v1]
        t2_2d = [(p.dot(u_ax), p.dot(v_ax)) for p in v2]
        ov_area = tri_overlap_area_2d(t1_2d, t2_2d)
        if ov_area < 1e-4:
            continue
        cat = "diff_mat" if m1 != m2 else ("cross_obj_same_mat" if o1 != o2 else "same_obj_same_mat")
        rec = {
            "o1": o1, "m1": m1, "o2": o2, "m2": m2,
            "dist_mm": round(dist * 1000, 2), "area_cm2": round(ov_area * 1e4, 2),
            "uvz": [round(x, 3) for x in world_to_uvz(c2)],
        }
        sat6[cat].append(rec)
        if dist <= 0.004:
            sat4[cat].append(rec)

    report["sat_4mm"] = {k: len(v) for k, v in sat4.items()}
    report["sat_6mm"] = {k: len(v) for k, v in sat6.items()}
    report["sat_4mm_samples"] = {k: v[:5] for k, v in sat4.items()}
    report["sat_6mm_samples"] = {k: v[:5] for k, v in sat6.items()}

    # Floating island component-graph connectivity (tol = 18 mm from grounded Z <= 0.12 m)
    TOL = 0.018
    n_isl = len(islands_info)
    # Build per-island BVH for exact distance checks when AABBs overlap within TOL
    # Use spatial hash grid on AABBs expanded by TOL
    cell = 1.0
    grid = defaultdict(list)
    for idx, isl in enumerate(islands_info):
        mn, mx = isl["mn"], isl["mx"]
        for ix in range(int(math.floor((mn.x - TOL) / cell)), int(math.floor((mx.x + TOL) / cell)) + 1):
            for iy in range(int(math.floor((mn.y - TOL) / cell)), int(math.floor((mx.y + TOL) / cell)) + 1):
                for iz in range(int(math.floor((mn.z - TOL) / cell)), int(math.floor((mx.z + TOL) / cell)) + 1):
                    grid[(ix, iy, iz)].append(idx)

    # Lazy BVH per island
    isl_bvhs = {}
    def get_bvh(idx):
        if idx not in isl_bvhs:
            isl = islands_info[idx]
            vs = []
            fs = []
            for face_pts in isl["faces"]:
                base = len(vs)
                vs.extend(face_pts)
                for k in range(1, len(face_pts) - 1):
                    fs.append((base, base + k, base + k + 1))
            isl_bvhs[idx] = BVHTree.FromPolygons(vs, fs, all_triangles=True)
        return isl_bvhs[idx]

    grounded = [False] * n_isl
    q = deque()
    for idx, isl in enumerate(islands_info):
        if isl["mn"].z <= 0.12:
            grounded[idx] = True
            q.append(idx)

    def aabb_dist_le(a, b, tol):
        return (
            a["mn"].x <= b["mx"].x + tol and b["mn"].x <= a["mx"].x + tol and
            a["mn"].y <= b["mx"].y + tol and b["mn"].y <= a["mx"].y + tol and
            a["mn"].z <= b["mx"].z + tol and b["mn"].z <= a["mx"].z + tol
        )

    def islands_touch(i, j, tol):
        b1 = get_bvh(i)
        b2 = get_bvh(j)
        if b1.overlap(b2):
            return True
        # Check vertex-to-surface both ways
        for p in islands_info[i]["pts"]:
            loc, _, _, d = b2.find_nearest(p, tol)
            if loc is not None and d <= tol:
                return True
        for p in islands_info[j]["pts"]:
            loc, _, _, d = b1.find_nearest(p, tol)
            if loc is not None and d <= tol:
                return True
        # Check edge midpoints if large boxes touch flat face-to-face
        for face in islands_info[i]["faces"]:
            c = sum(face, Vector((0, 0, 0))) / len(face)
            loc, _, _, d = b2.find_nearest(c, tol)
            if loc is not None and d <= tol:
                return True
        for face in islands_info[j]["faces"]:
            c = sum(face, Vector((0, 0, 0))) / len(face)
            loc, _, _, d = b1.find_nearest(c, tol)
            if loc is not None and d <= tol:
                return True
        return False

    while q:
        cur = q.popleft()
        isl = islands_info[cur]
        mn, mx = isl["mn"], isl["mx"]
        cands = set()
        for ix in range(int(math.floor((mn.x - TOL) / cell)), int(math.floor((mx.x + TOL) / cell)) + 1):
            for iy in range(int(math.floor((mn.y - TOL) / cell)), int(math.floor((mx.y + TOL) / cell)) + 1):
                for iz in range(int(math.floor((mn.z - TOL) / cell)), int(math.floor((mx.z + TOL) / cell)) + 1):
                    for nb in grid[(ix, iy, iz)]:
                        if not grounded[nb]:
                            cands.add(nb)
        for nb in cands:
            if aabb_dist_le(isl, islands_info[nb], TOL) and islands_touch(cur, nb, TOL):
                grounded[nb] = True
                q.append(nb)

    floating_list = []
    # Build combined BVH of grounded islands for nearest distance reporting
    g_verts, g_tris = [], []
    for idx, isl in enumerate(islands_info):
        if not grounded[idx]:
            continue
        for face_pts in isl["faces"]:
            base = len(g_verts)
            g_verts.extend(face_pts)
            for k in range(1, len(face_pts) - 1):
                g_tris.append((base, base + k, base + k + 1))
    g_bvh = BVHTree.FromPolygons(g_verts, g_tris, all_triangles=True) if g_tris else None

    for idx, isl in enumerate(islands_info):
        if grounded[idx]:
            continue
        min_d = 999.0
        if g_bvh is not None:
            for p in isl["pts"]:
                loc, _, _, d = g_bvh.find_nearest(p)
                if loc is not None and d < min_d:
                    min_d = d
        c = (isl["mn"] + isl["mx"]) * 0.5
        floating_list.append({
            "obj": isl["obj"], "mats": isl["mats"],
            "dist_mm": round(min_d * 1000, 1),
            "uvz": [round(x, 3) for x in world_to_uvz(c)],
            "z_range": [round(isl["mn"].z, 3), round(isl["mx"].z, 3)],
        })
    floating_list.sort(key=lambda x: -x["dist_mm"])
    report["floating_gt_18mm_count"] = len(floating_list)
    report["floating_samples"] = floating_list[:15]

    # Glazing raycast check (all large glass panes > 0.08 m^2)
    # Build non-glass BVH
    ng_verts, ng_tris = [], []
    glass_panes = []
    for obj in mesh_objs:
        me = obj.data
        mw = obj.matrix_world
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces:
            mat_n = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
            is_glass = ("glass" in mat_n.lower() or "glaz" in mat_n.lower()) and ("mirror" not in mat_n.lower())
            pts = [mw @ l.vert.co for l in f.loops]
            if is_glass:
                area = f.calc_area()
                if area > 0.08:
                    fc = sum(pts, Vector((0, 0, 0))) / len(pts)
                    n = (mw.to_3x3() @ f.normal).normalized()
                    # Check only exterior shell windows (exclude interior shower doors)
                    u, v, z = world_to_uvz(fc)
                    if abs(u) > 12.1 or abs(v) > 8.9 or (v > 7.75 and abs(u) < 9.0):
                        glass_panes.append((obj.name, mat_n, fc, n, area, (u, v, z)))
            else:
                base = len(ng_verts)
                ng_verts.extend(pts)
                for k in range(1, len(pts) - 1):
                    ng_tris.append((base, base + k, base + k + 1))
        bm.free()

    ng_bvh = BVHTree.FromPolygons(ng_verts, ng_tris, all_triangles=True)
    blocked_glazing = []
    for oname, mname, fc, n, area, uvz in glass_panes:
        # Check outward & inward rays up to 0.35 m
        hit_p, _, _, d_p = ng_bvh.ray_cast(fc + n * 0.025, n, 0.35)
        hit_m, _, _, d_m = ng_bvh.ray_cast(fc - n * 0.025, -n, 0.35)
        if hit_p is not None or hit_m is not None:
            blocked_glazing.append({
                "obj": oname, "mat": mname, "uvz": [round(x, 3) for x in uvz],
                "d_plus": round(d_p, 3) if hit_p else None,
                "d_minus": round(d_m, 3) if hit_m else None,
            })
    report["exterior_glass_panes_checked"] = len(glass_panes)
    report["blocked_glazing_count"] = len(blocked_glazing)
    report["blocked_glazing_samples"] = blocked_glazing[:15]

    # Direct sky leaks (64 golden-spiral upward hemisphere rays from all 26 lights)
    full_bvh = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True)
    sky_leaks = []
    N_RAYS = 64
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for l in lights:
        orig = l.matrix_world.translation
        leaks_here = 0
        for k in range(N_RAYS):
            z_dir = 0.08 + 0.92 * (k + 0.5) / N_RAYS
            r = math.sqrt(max(0.0, 1.0 - z_dir * z_dir))
            th = golden * k
            dvec = Vector((r * math.cos(th), r * math.sin(th), z_dir)).normalized()
            hit, _, _, _ = full_bvh.ray_cast(orig, dvec, 50.0)
            if hit is None:
                leaks_here += 1
        if leaks_here > 0:
            sky_leaks.append({"light": l.name, "leaked_rays": leaks_here, "uvz": [round(x, 3) for x in world_to_uvz(orig)]})
    report["sky_leaks_count"] = len(sky_leaks)
    report["sky_leaks"] = sky_leaks

    # TARGETED ARCHITECTURAL DIAGNOSTIC PROBES
    arch_checks = {}

    # Check 1: 2F Stair Gallery top step egress! Find stair treads & 2F railings near U in [2.5, 8.5], V in [1.0, 6.0]
    stair_2f_hits = {}
    # Cast horizontal walking rays at Z = 4.50 m (waist height on Floor 2) from center of stair opening out in +U, -U, +V, -V
    # First locate upper stair treads (Z between 2.4 and 4.0 in Foyer U in [2.5, 8.5], V in [1.0, 6.0])
    tread_pts = []
    for obj in [bpy.data.objects["ChiPsi_Interior_1F_Walls_Stairs_Trim"], bpy.data.objects["ChiPsi_Interior_2F_Walls_Ceiling_Trim"]]:
        mw = obj.matrix_world
        for poly in obj.data.polygons:
            n = (mw.to_3x3() @ poly.normal).normalized()
            if n.z > 0.95:
                c = mw @ poly.center
                u, v, z = world_to_uvz(c)
                if 2.5 < u < 8.5 and 1.0 < v < 6.0 and 2.5 < z < 4.0:
                    tread_pts.append((round(u, 3), round(v, 3), round(z, 3)))
    tread_pts.sort(key=lambda x: -x[2])
    stair_2f_hits["highest_upper_treads_uvz"] = tread_pts[:8]
    if tread_pts:
        tu, tv, tz = tread_pts[0]
        # Cast horizontal rays from just above top tread at Z = tz + 0.55 m in all 4 cardinal UV directions
        dirs = {"+U": EU, "-U": -EU, "+V": EV, "-V": -EV}
        egress_rays = {}
        orig = uvz_to_world(tu, tv, tz + 0.55)
        for dname, dvec in dirs.items():
            hit, hn, idx, dist = full_bvh.ray_cast(orig, dvec, 2.5)
            egress_rays[dname] = {
                "dist_m": round(dist, 3) if hit else None,
                "hit_obj": tri_meta[idx][0] if hit else None,
                "hit_mat": tri_meta[idx][1] if hit else None,
            }
        stair_2f_hits["top_tread_waist_rays"] = egress_rays
    arch_checks["main_stair_2f_egress"] = stair_2f_hits

    # Check 2: Rm210 doorway access (L2_Rm210 is at UVZ=(10.3, -7.6, 6.89))
    # Scan along U = 8.0..12.1 and V = -9.2..-1.0 at Z = 4.90 m to find wall gaps into Rm210
    rm210_orig = uvz_to_world(10.3, -7.6, 4.90)
    rm210_scan = []
    for du in [-1.5, -1.0, -0.5, 0.0, 0.5, 1.0]:
        # Ray toward +V (north toward stairwell/corridor)
        hit, _, idx, dist = full_bvh.ray_cast(uvz_to_world(10.3 + du, -7.6, 4.90), EV, 8.0)
        rm210_scan.append({"u": round(10.3 + du, 2), "dir": "+V", "dist_m": round(dist, 3) if hit else None, "hit_obj": tri_meta[idx][0] if hit else None})
    for dv in [-1.2, -0.6, 0.0, 0.6, 1.2, 1.8]:
        # Ray toward -U (west toward Rm209)
        hit, _, idx, dist = full_bvh.ray_cast(uvz_to_world(10.3, -7.6 + dv, 4.90), -EU, 4.0)
        rm210_scan.append({"v": round(-7.6 + dv, 2), "dir": "-U", "dist_m": round(dist, 3) if hit else None, "hit_obj": tri_meta[idx][0] if hit else None})
    arch_checks["rm210_access_scan"] = rm210_scan

    # Check 3: Butler's Pantry (UVZ=(-5.95, 0.0, 1.5)) doorways in all 4 directions
    pantry_scan = []
    for u_s in [-8.0, -7.0, -6.0, -5.0, -4.0]:
        for dname, dvec in [("+V", EV), ("-V", -EV)]:
            hit, _, idx, dist = full_bvh.ray_cast(uvz_to_world(u_s, 0.0, 1.5), dvec, 4.0)
            pantry_scan.append({"u": u_s, "dir": dname, "dist_m": round(dist, 3) if hit else None, "hit_mat": tri_meta[idx][1] if hit else None})
    for v_s in [-1.2, -0.4, 0.4, 1.2]:
        for dname, dvec in [("+U", EU), ("-U", -EU)]:
            hit, _, idx, dist = full_bvh.ray_cast(uvz_to_world(-5.95, v_s, 1.5), dvec, 4.0)
            pantry_scan.append({"v": v_s, "dir": dname, "dist_m": round(dist, 3) if hit else None, "hit_mat": tri_meta[idx][1] if hit else None})
    arch_checks["pantry_access_scan"] = pantry_scan

    # Check 4: 2F Communal Bath SW exterior windows vs 3 toilet stalls (U ~ -12.15..-10.5, V in [-9.2, -1.2], Z in [3.9, 6.8])
    sw_2f_windows = []
    for oname, mname, fc, n, area, uvz in glass_panes:
        u, v, z = uvz
        if u < -11.5 and v < 0.0 and z > 3.8:
            # Cast ray INWARD (+U) from window center to see if toilet stall partition/door blocks it within 1.8m!
            hit, _, idx, dist = ng_bvh.ray_cast(fc + EU * 0.20, EU, 2.5)
            sw_2f_windows.append({
                "uvz": [round(x, 3) for x in uvz],
                "inward_hit_dist_m": round(dist, 3) if hit else None,
                "inward_hit_obj": tri_meta[idx][0] if hit else None,
                "inward_hit_mat": tri_meta[idx][1] if hit else None,
            })
    arch_checks["bath_2f_sw_windows"] = sw_2f_windows

    # Check 5: Great Hall Fireplace logs/embers check (near U ~ 0.1, V ~ 2.0, Z in [0.5, 1.8])
    fp_mats = defaultdict(int)
    for obj in [bpy.data.objects["ChiPsi_Interior_1F_Furnishings"], bpy.data.objects["ChiPsi_Interior_1F_Walls_Stairs_Trim"]]:
        mw = obj.matrix_world
        me = obj.data
        for poly in me.polygons:
            c = mw @ poly.center
            u, v, z = world_to_uvz(c)
            if -1.5 < u < 1.8 and 1.2 < v < 3.0 and 0.45 < z < 1.8:
                mn = me.materials[poly.material_index].name if (0 <= poly.material_index < len(me.materials) and me.materials[poly.material_index]) else "None"
                fp_mats[mn] += 1
    arch_checks["fireplace_region_mats"] = dict(fp_mats)

    report["arch_checks"] = arch_checks

    with open(os.path.join(OUT_DIR, "inspection_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print("AUDIT_COMPLETE:", json.dumps({
        "sha256": report["sha256"],
        "massing_leaks": len(report["massing_leaks"]),
        "unpacked_imgs": len(report["unpacked_images"]),
        "flat_2node": len(report["flat_2node_materials"]),
        "vis_lights": len(report["visible_lights"]),
        "inverted": report["inverted_closed_shells"],
        "neg_uv_vis": report["neg_uv_visible_count"],
        "sat4": report["sat_4mm"],
        "sat6": report["sat_6mm"],
        "floating_18mm": report["floating_gt_18mm_count"],
        "blocked_glazing": report["blocked_glazing_count"],
        "sky_leaks": report["sky_leaks_count"],
    }))
    return report

def setup_cycles():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 854
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    # Add temporary sky world (Blender 5.3.1 MULTIPLE_SCATTERING, no dust_density!)
    world = bpy.data.worlds.new("_VerifierSky")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.30
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(220.0)
    sky.air_density = 1.1
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Add temporary matte ground plane at Z = -0.004
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=90.0)
    gme = bpy.data.meshes.new("_VerifierGroundMesh")
    bm.to_mesh(gme)
    bm.free()
    gobj = bpy.data.objects.new("_VerifierGround", gme)
    gobj.location = (0, 0, -0.004)
    gmat = bpy.data.materials.new("_VerifierGroundMat")
    gmat.use_nodes = True
    bsdf = gmat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.20, 0.24, 0.16, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.95
    gme.materials.append(gmat)
    scene.collection.objects.link(gobj)

    cam_data = bpy.data.cameras.new("_VerifierCam")
    cam_obj = bpy.data.objects.new("_VerifierCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj

def render_probe(cam_obj, fname, cam_uvz, tgt_uvz, lens=28.0, exposure=0.0, sun_rot=220.0):
    scene = bpy.context.scene
    scene.view_settings.exposure = exposure
    for n in scene.world.node_tree.nodes:
        if n.type == "TEX_SKY":
            n.sun_rotation = math.radians(sun_rot)
    loc = uvz_to_world(*cam_uvz)
    tgt = uvz_to_world(*tgt_uvz)
    cam_obj.location = loc
    direction = (tgt - loc).normalized()
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 300.0
    out_path = os.path.join(RENDERS_DIR, fname)
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {fname}")

run_audit()
cam = setup_cycles()

# Exterior independent verification probes
render_probe(cam, "r01_v_ext_01_nw_front_close.png", (0.5, 22.0, 4.2), (1.0, 8.2, 4.2), lens=36.0, exposure=0.0, sun_rot=200.0)
render_probe(cam, "r01_v_ext_02_se_rear_vents_patio.png", (10.0, -24.0, 6.2), (-1.0, -7.0, 4.6), lens=35.0, exposure=0.0, sun_rot=45.0)

# Interior independent verification probes (targeted at every suspect spot!)
# 1. 2F Main Staircase top egress check (looking straight at top step U=3.54, V=4.425 & surrounding guardrails)
render_probe(cam, "r01_v_int_01_2f_stair_top_egress.png", (7.4, 6.4, 5.45), (3.6, 3.8, 4.35), lens=24.0, exposure=0.25)
# 2. 1F Great Hall Fireplace close-up (straight into firebox + right side Dining archway trim)
render_probe(cam, "r01_v_int_02_1f_fireplace_trim.png", (-0.5, 6.6, 1.55), (0.8, 1.8, 1.35), lens=26.0, exposure=0.30)
# 3. 1F Commercial Kitchen wide angle (showing upper/lower cabinets, double sink, range/hood, fridges)
render_probe(cam, "r01_v_int_03_1f_kitchen_wide.png", (-4.2, -4.6, 2.05), (-10.8, -6.2, 1.55), lens=20.0, exposure=0.25)
# 4. 1F Butler's Pantry / Mudroom (inside pantry looking toward kitchen doorway & dining)
render_probe(cam, "r01_v_int_04_1f_pantry.png", (-8.1, 0.2, 1.85), (-4.0, -0.4, 1.55), lens=22.0, exposure=0.30)
# 5. 2F Communal Spa Bath angled toward toilet stalls + SW windows + shower stalls
render_probe(cam, "r01_v_int_05_2f_bath_stalls_windows.png", (-8.3, -2.1, 5.55), (-11.6, -6.8, 5.15), lens=21.0, exposure=0.25)
# 6. 2F East Corridor looking directly at SE Egress Stairwell & Rm210 access corridor
render_probe(cam, "r01_v_int_06_2f_se_stair_rm210.png", (7.0, 0.0, 5.45), (10.5, -5.0, 5.15), lens=22.0, exposure=0.30)
# 7. 1F SE Egress Stairwell & Rear Corner
render_probe(cam, "r01_v_int_07_1f_se_stair.png", (10.8, -0.6, 2.0), (10.8, -7.0, 1.45), lens=22.0, exposure=0.35)
# 8. 2F Rm210 interior (verifying Rm210 doorway & layout)
render_probe(cam, "r01_v_int_08_2f_rm210_interior.png", (11.7, -8.8, 5.45), (9.2, -6.4, 5.10), lens=22.0, exposure=0.30)
# 9. 1F Laundry overhead shelf floating gap close-up (U=-8.915, V=1.76..4.72, Z=1.87..2.37)
render_probe(cam, "r01_v_int_09_1f_laundry_shelf_gap.png", (-9.8, 1.1, 2.05), (-8.85, 3.3, 2.02), lens=32.0, exposure=0.25)
