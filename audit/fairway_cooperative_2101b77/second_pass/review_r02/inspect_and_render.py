import bpy
import bmesh
import json
import math
import hashlib
import os
from collections import defaultdict, deque
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BLEND_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/fairway_cooperative_2101b77.blend"
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/fairway_cooperative_2101b77/second_pass/review_r02"
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDERS_DIR, exist_ok=True)

ORIGIN = Vector((-1148.6409, 524.7750, 0.0))
EU = Vector((0.514994, -0.857194, 0.0)).normalized()
EV = Vector((0.857194, 0.514994, 0.0)).normalized()
EZ = Vector((0.0, 0.0, 1.0))

def uvz_to_world(u, v, z):
    return ORIGIN + EU * u + EV * v + EZ * z

def world_to_uvz(p):
    d = p - ORIGIN
    return (d.dot(EU), d.dot(EV), p.z)

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def clip_poly_2d(poly, a, b):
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
    def area2(p):
        s = 0.0
        for i in range(len(p)):
            j = (i + 1) % len(p)
            s += p[i][0] * p[j][1] - p[j][0] * p[i][1]
        return s
    p1, p2 = list(t1), list(t2)
    if area2(p1) < 0: p1.reverse()
    if area2(p2) < 0: p2.reverse()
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
    report["blender_version"] = bpy.app.version_string

    report["scene_name"] = bpy.context.scene.name
    report["all_scenes"] = [s.name for s in bpy.data.scenes]
    report["collections"] = [c.name for c in bpy.data.collections]
    root = bpy.data.objects.get("AssetRoot_fairway_cooperative_2101b77")
    report["root_exists"] = root is not None
    report["unparented_objects"] = [o.name for o in bpy.data.objects if o != root and o.parent != root]
    report["cameras_count"] = len(bpy.data.cameras)
    report["fonts_count"] = len(bpy.data.fonts)
    report["curves_count"] = len(bpy.data.curves)
    report["libraries_count"] = len(bpy.data.libraries)

    packed_imgs, unpacked_imgs, broken_imgs, non_empty_fp = [], [], [], []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        if img.filepath:
            non_empty_fp.append({"name": img.name, "filepath": img.filepath})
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
    report["non_empty_image_filepaths"] = non_empty_fp

    flat_2node = []
    tex_img_mats = set()
    for mat in bpy.data.materials:
        if mat.node_tree is None or len(mat.node_tree.nodes) <= 2:
            flat_2node.append(mat.name)
        else:
            for nd in mat.node_tree.nodes:
                if nd.type == "TEX_IMAGE":
                    tex_img_mats.add(mat.name)
    report["materials_total"] = len(bpy.data.materials)
    report["flat_2node_materials"] = flat_2node
    report["tex_image_materials"] = sorted(tex_img_mats)

    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    vis_lights = [l.name for l in lights if (l.visible_camera or l.visible_glossy or l.visible_transmission)]
    report["lights_total"] = len(lights)
    report["visible_lights"] = vis_lights

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    report["mesh_objects_count"] = len(mesh_objs)
    report["mesh_names"] = [o.name for o in mesh_objs]

    all_verts, all_tris, tri_meta = [], [], []
    min_xyz = [1e9, 1e9, 1e9]
    max_xyz = [-1e9, -1e9, -1e9]
    total_verts = total_polys = 0
    islands_total = closed_islands = 0
    non_manifold_edges = 0
    inverted_shells = []
    islands_info = []
    mirrored_tex_panels = []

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
        wcoords = [mw @ v.co for v in bm.verts]
        for p in wcoords:
            for k in range(3):
                if p[k] < min_xyz[k]: min_xyz[k] = p[k]
                if p[k] > max_xyz[k]: max_xyz[k] = p[k]

        for e in bm.edges:
            if len(e.link_faces) != 2:
                non_manifold_edges += 1

        if uv_layer is not None:
            for f in bm.faces:
                mat_n = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
                if mat_n not in tex_img_mats:
                    continue
                loops = f.loops
                if len(loops) < 3: continue
                uvs = [l[uv_layer].uv for l in loops]
                a2 = sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y - uvs[(i + 1) % len(uvs)].x * uvs[i].y for i in range(len(uvs)))
                if a2 < -1e-6:
                    fc = mw @ f.calc_center_median()
                    mirrored_tex_panels.append({"obj": obj.name, "mat": mat_n, "area2": round(a2, 6), "uvz": [round(x, 3) for x in world_to_uvz(fc)]})

        visited = [False] * len(bm.verts)
        for v in bm.verts:
            if visited[v.index]: continue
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

            is_closed = len(comp_faces) >= 4
            if is_closed:
                for f in comp_faces:
                    for e in f.edges:
                        if len(e.link_faces) != 2:
                            is_closed = False
                            break
                    if not is_closed: break
            pts = [wcoords[vi] for vi in comp_verts]
            if is_closed:
                closed_islands += 1
                cent = sum(pts, Vector((0, 0, 0))) / len(pts)
                vol = 0.0
                for f in comp_faces:
                    vs = [wcoords[l.vert.index] - cent for l in f.loops]
                    for i in range(1, len(vs) - 1):
                        vol += vs[0].dot(vs[i].cross(vs[i + 1])) / 6.0
                if vol < -1e-7:
                    mats = sorted({me.materials[f.material_index].name for f in comp_faces if 0 <= f.material_index < len(me.materials) and me.materials[f.material_index]})
                    inverted_shells.append({"obj": obj.name, "vol": round(vol, 7), "mats": mats, "uvz": [round(x, 3) for x in world_to_uvz(cent)]})

            mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            mats = sorted({me.materials[f.material_index].name for f in comp_faces if 0 <= f.material_index < len(me.materials) and me.materials[f.material_index]})
            islands_info.append({
                "id": islands_total - 1, "obj": obj.name, "mats": mats,
                "mn": mn, "mx": mx, "pts": pts,
                "faces": [[wcoords[l.vert.index] for l in f.loops] for f in comp_faces],
            })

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
            cr = (p1 - p0).cross(p2 - p0)
            area = cr.length * 0.5
            if area < 1e-8: continue
            n = cr.normalized()
            all_tris.append(idxs)
            tri_meta.append((obj.name, mat_n, n, n.dot(p0), (p0, p1, p2), area))
        bm.free()

    report["total_verts"] = total_verts
    report["total_polys"] = total_polys
    report["total_tris"] = len(all_tris)
    report["world_bounds_m"] = {
        "x": [round(min_xyz[0], 4), round(max_xyz[0], 4)],
        "y": [round(min_xyz[1], 4), round(max_xyz[1], 4)],
        "z": [round(min_xyz[2], 4), round(max_xyz[2], 4)],
    }
    report["islands_total"] = islands_total
    report["closed_islands"] = closed_islands
    report["non_manifold_edges"] = non_manifold_edges
    report["inverted_closed_shells"] = len(inverted_shells)
    report["inverted_shell_samples"] = inverted_shells[:10]
    report["mirrored_tex_panels_count"] = len(mirrored_tex_panels)
    report["mirrored_tex_panels_samples"] = mirrored_tex_panels[:10]

    # Exact BVH SAT 4mm & 6mm (dot >= 0.994, area >= 1e-4 m^2)
    bvh_sat = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True, epsilon=0.0065)
    pairs = bvh_sat.overlap(bvh_sat)
    sat4 = {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []}
    sat6 = {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []}
    seen = set()
    for i, j in pairs:
        if i >= j or (i, j) in seen: continue
        seen.add((i, j))
        o1, m1, n1, d1, v1, a1 = tri_meta[i]
        o2, m2, n2, d2, v2, a2 = tri_meta[j]
        if n1.dot(n2) < 0.994: continue
        c2 = (v2[0] + v2[1] + v2[2]) / 3.0
        dist = abs(n1.dot(c2) - d1)
        if dist > 0.006: continue
        up = Vector((0, 0, 1)) if abs(n1.z) < 0.9 else Vector((1, 0, 0))
        ux = n1.cross(up).normalized()
        vx = n1.cross(ux).normalized()
        ov_area = tri_overlap_area_2d([(p.dot(ux), p.dot(vx)) for p in v1], [(p.dot(ux), p.dot(vx)) for p in v2])
        if ov_area < 1e-4: continue
        cat = "diff_mat" if m1 != m2 else ("cross_obj_same_mat" if o1 != o2 else "same_obj_same_mat")
        rec = {"o1": o1, "m1": m1, "o2": o2, "m2": m2, "dist_mm": round(dist * 1000, 2), "area_cm2": round(ov_area * 1e4, 2), "uvz": [round(x, 3) for x in world_to_uvz(c2)]}
        sat6[cat].append(rec)
        if dist <= 0.004: sat4[cat].append(rec)
    report["sat_4mm"] = {k: len(v) for k, v in sat4.items()}
    report["sat_6mm"] = {k: len(v) for k, v in sat6.items()}
    report["sat_4mm_samples"] = {k: v[:5] for k, v in sat4.items()}
    report["sat_6mm_samples"] = {k: v[:5] for k, v in sat6.items()}

    # Component-graph BFS floating check across ALL 15 meshes (tol = 18 mm from Z <= 0.12 m)
    TOL = 0.018
    n_isl = len(islands_info)
    cell = 1.2
    grid = defaultdict(list)
    for idx, isl in enumerate(islands_info):
        mn, mx = isl["mn"], isl["mx"]
        for ix in range(int(math.floor((mn.x - TOL) / cell)), int(math.floor((mx.x + TOL) / cell)) + 1):
            for iy in range(int(math.floor((mn.y - TOL) / cell)), int(math.floor((mx.y + TOL) / cell)) + 1):
                for iz in range(int(math.floor((mn.z - TOL) / cell)), int(math.floor((mx.z + TOL) / cell)) + 1):
                    grid[(ix, iy, iz)].append(idx)

    isl_bvhs = {}
    def get_bvh(idx):
        if idx not in isl_bvhs:
            vs, fs = [], []
            for fp in islands_info[idx]["faces"]:
                b = len(vs); vs.extend(fp)
                for k in range(1, len(fp) - 1): fs.append((b, b + k, b + k + 1))
            isl_bvhs[idx] = BVHTree.FromPolygons(vs, fs, all_triangles=True)
        return isl_bvhs[idx]

    def aabb_le(a, b, tol):
        return (a["mn"].x <= b["mx"].x + tol and b["mn"].x <= a["mx"].x + tol and
                a["mn"].y <= b["mx"].y + tol and b["mn"].y <= a["mx"].y + tol and
                a["mn"].z <= b["mx"].z + tol and b["mn"].z <= a["mx"].z + tol)

    def isl_touch(i, j, tol):
        b1, b2 = get_bvh(i), get_bvh(j)
        if b1.overlap(b2): return True
        for p in islands_info[i]["pts"]:
            loc, _, _, d = b2.find_nearest(p, tol)
            if loc is not None and d <= tol: return True
        for p in islands_info[j]["pts"]:
            loc, _, _, d = b1.find_nearest(p, tol)
            if loc is not None and d <= tol: return True
        for face in islands_info[i]["faces"]:
            c = sum(face, Vector((0, 0, 0))) / len(face)
            loc, _, _, d = b2.find_nearest(c, tol)
            if loc is not None and d <= tol: return True
        for face in islands_info[j]["faces"]:
            c = sum(face, Vector((0, 0, 0))) / len(face)
            loc, _, _, d = b1.find_nearest(c, tol)
            if loc is not None and d <= tol: return True
        return False

    grounded = [False] * n_isl
    q = deque()
    for idx, isl in enumerate(islands_info):
        if isl["mn"].z <= 0.12:
            grounded[idx] = True
            q.append(idx)
    while q:
        cur = q.popleft()
        isl = islands_info[cur]
        mn, mx = isl["mn"], isl["mx"]
        cands = set()
        for ix in range(int(math.floor((mn.x - TOL) / cell)), int(math.floor((mx.x + TOL) / cell)) + 1):
            for iy in range(int(math.floor((mn.y - TOL) / cell)), int(math.floor((mx.y + TOL) / cell)) + 1):
                for iz in range(int(math.floor((mn.z - TOL) / cell)), int(math.floor((mx.z + TOL) / cell)) + 1):
                    for nb in grid[(ix, iy, iz)]:
                        if not grounded[nb]: cands.add(nb)
        for nb in cands:
            if aabb_le(isl, islands_info[nb], TOL) and isl_touch(cur, nb, TOL):
                grounded[nb] = True
                q.append(nb)

    g_verts, g_tris = [], []
    for idx, isl in enumerate(islands_info):
        if not grounded[idx]: continue
        for fp in isl["faces"]:
            b = len(g_verts); g_verts.extend(fp)
            for k in range(1, len(fp) - 1): g_tris.append((b, b + k, b + k + 1))
    g_bvh = BVHTree.FromPolygons(g_verts, g_tris, all_triangles=True) if g_tris else None

    floating_list = []
    for idx, isl in enumerate(islands_info):
        if grounded[idx]: continue
        min_d = 999.0
        if g_bvh is not None:
            for p in isl["pts"]:
                loc, _, _, d = g_bvh.find_nearest(p)
                if loc is not None and d < min_d: min_d = d
        c = (isl["mn"] + isl["mx"]) * 0.5
        floating_list.append({
            "obj": isl["obj"], "mats": isl["mats"], "dist_mm": round(min_d * 1000, 1),
            "uvz": [round(x, 3) for x in world_to_uvz(c)], "z_range": [round(isl["mn"].z, 3), round(isl["mx"].z, 3)],
        })
    floating_list.sort(key=lambda x: -x["dist_mm"])
    report["floating_gt_18mm_count"] = len(floating_list)
    report["floating_samples"] = floating_list[:20]

    # Deep Exterior Glazing Clear Check (0.25m structural + 0.65m furniture/art)
    ng_verts, ng_tris, ng_meta = [], [], []
    for obj in mesh_objs:
        if obj.name == "FCH_Exterior_Glazing": continue
        me = obj.data; mw = obj.matrix_world
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:])
        for f in bm.faces:
            mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
            b = len(ng_verts)
            for l in f.loops: ng_verts.append(mw @ l.vert.co)
            ng_tris.append((b, b + 1, b + 2))
            ng_meta.append((obj.name, mn))
        bm.free()
    ng_bvh = BVHTree.FromPolygons(ng_verts, ng_tris, all_triangles=True)

    glaz_obj = bpy.data.objects["FCH_Exterior_Glazing"]
    mw_g = glaz_obj.matrix_world
    bm_g = bmesh.new(); bm_g.from_mesh(glaz_obj.data)
    panes_checked = 0
    blocked_struct = []
    blocked_interior_furn = []
    for f in bm_g.faces:
        if f.calc_area() < 0.08: continue
        panes_checked += 1
        pts = [mw_g @ l.vert.co for l in f.loops]
        fc = sum(pts, Vector((0, 0, 0))) / len(pts)
        n = (mw_g.to_3x3() @ f.normal).normalized()
        uvz = world_to_uvz(fc)
        to_in = (uvz_to_world(17.4, 7.3, fc.z) - fc).normalized()
        n_in = n if n.dot(to_in) >= 0 else -n
        sample_pts = [fc] + [fc.lerp(p, 0.65) for p in pts[:4]]
        hit_s = None
        hit_f = None
        for sp in sample_pts:
            hp, _, ip, dp = ng_bvh.ray_cast(sp + n_in * 0.02, n_in, 0.25)
            hm, _, im, dm = ng_bvh.ray_cast(sp - n_in * 0.02, -n_in, 0.25)
            if hp is not None and "Furn" not in ng_meta[ip][0] and "Trim" not in ng_meta[ip][0]:
                hit_s = {"dist": round(dp, 3), "obj": ng_meta[ip][0], "mat": ng_meta[ip][1]}
            elif hm is not None and "Furn" not in ng_meta[im][0] and "Trim" not in ng_meta[im][0]:
                hit_s = {"dist": round(dm, 3), "obj": ng_meta[im][0], "mat": ng_meta[im][1]}
            hf, _, ifu, df = ng_bvh.ray_cast(sp + n_in * 0.02, n_in, 0.65)
            if hf is not None and ("Furn" in ng_meta[ifu][0]):
                if hit_f is None or df < hit_f["dist"]:
                    hit_f = {"dist": round(df, 3), "obj": ng_meta[ifu][0], "mat": ng_meta[ifu][1]}
        if hit_s:
            blocked_struct.append({"uvz": [round(x, 2) for x in uvz], **hit_s})
        if hit_f:
            blocked_interior_furn.append({"uvz": [round(x, 2) for x in uvz], **hit_f})
    bm_g.free()
    report["exterior_panes_checked"] = panes_checked
    report["blocked_glazing_structural_count"] = len(blocked_struct)
    report["blocked_glazing_structural_samples"] = blocked_struct[:15]
    report["window_blocked_by_furniture_count"] = len(blocked_interior_furn)
    report["window_blocked_by_furniture_samples"] = blocked_interior_furn[:30]

    # Direct sky leaks (64 golden-spiral upward rays x ALL lights)
    full_bvh = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True)
    sky_leaks = []
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for l in lights:
        orig = l.matrix_world.translation
        leaks_here = 0
        for k in range(64):
            z_dir = 0.08 + 0.92 * (k + 0.5) / 64.0
            r = math.sqrt(max(0.0, 1.0 - z_dir * z_dir))
            th = golden * k
            dvec = Vector((r * math.cos(th), r * math.sin(th), z_dir)).normalized()
            if full_bvh.ray_cast(orig, dvec, 60.0)[0] is None:
                leaks_here += 1
        if leaks_here > 0:
            sky_leaks.append({"light": l.name, "leaked_rays": leaks_here, "uvz": [round(x, 2) for x in world_to_uvz(orig)]})
    report["sky_leaks_count"] = len(sky_leaks)
    report["sky_leaks"] = sky_leaks

    # Targeted R02 architectural verification checks
    arch = {}
    # 1. East-Stair North rooms (U=22.6..26.8, V=12.1..15.1): check doors/lights/furn on L0, L1, L2
    east_north = {}
    for lvl, z_fl, z_hi in [("L0", 0.05, 3.0), ("L1", 3.25, 6.2), ("L2", 6.45, 9.4)]:
        lights_in = []
        for l in lights:
            u, v, z = world_to_uvz(l.matrix_world.translation)
            if 22.5 <= u <= 26.9 and 12.0 <= v <= 15.1 and z_fl <= z <= z_hi:
                lights_in.append({"name": l.name, "uvz": [round(u, 2), round(v, 2), round(z, 2)]})
        # Raycast east wall (u=26.85) across V=12.5..14.6 at z=z_fl+1.1
        e_hits = []
        for v_s in [12.6, 13.0, 13.4, 13.8, 14.2, 14.6]:
            hit, _, idx, dist = full_bvh.ray_cast(uvz_to_world(25.0, v_s, z_fl + 1.1), EU, 3.5)
            e_hits.append({"v": v_s, "dist": round(dist, 2) if hit else None, "obj": tri_meta[idx][0] if hit else None, "mat": tri_meta[idx][1] if hit else None})
        east_north[lvl] = {"lights": lights_in, "east_wall_u2685_scan": e_hits}
    arch["east_stair_north_rooms"] = east_north

    # 2. West & East Stairwell fire-door headroom check (cast +Z from floor inside landing directly in front of doors)
    headroom = {}
    for lvl, z_fl in [("L0", 0.10), ("L1", 3.30), ("L2", 6.50)]:
        # West Stair landing at u=10.97, v=3.20 (0.55m south of North fire door at v=3.75)
        hw, _, iw, dw = full_bvh.ray_cast(uvz_to_world(10.97, 3.20, z_fl), EZ, 4.0)
        # East Stair landing at u=23.17, v=9.15 (0.55m north of South fire door at v=8.60)
        he, _, ie, de = full_bvh.ray_cast(uvz_to_world(23.17, 9.15, z_fl), EZ, 4.0)
        headroom[lvl] = {
            "west_stair_clear_m": round(dw, 2) if hw else None,
            "west_hit_mat": tri_meta[iw][1] if hw else None,
            "east_stair_clear_m": round(de, 2) if he else None,
            "east_hit_mat": tri_meta[ie][1] if he else None,
        }
    arch["stair_door_headroom"] = headroom

    # 3. L1/L2 Bath corridor door clear check (cast +V from corridor v=8.0 across u=10.8..11.5)
    bath_clear = {}
    for lvl, z_fl in [("L1", 3.25), ("L2", 6.45)]:
        hits = []
        for u_s in [10.85, 11.15, 11.45]:
            h, _, idx, d = full_bvh.ray_cast(uvz_to_world(u_s, 8.75, z_fl + 1.0), EV, 3.0)
            hits.append({"u": u_s, "clear_m": round(d, 2) if h else None, "obj": tri_meta[idx][0] if h else None, "mat": tri_meta[idx][1] if h else None})
        bath_clear[lvl] = hits
    arch["bath_door_entry_clear"] = bath_clear

    # 4. L0 Laundry door clear check (cast +V from inside door at v=8.75 across u=31.8..32.6)
    laundry_clear = []
    for u_s in [31.9, 32.2, 32.5]:
        h, _, idx, d = full_bvh.ray_cast(uvz_to_world(u_s, 8.75, 1.05), EV, 6.5)
        laundry_clear.append({"u": u_s, "clear_m": round(d, 2) if h else None, "obj": tri_meta[idx][0] if h else None, "mat": tri_meta[idx][1] if h else None})
    arch["l0_laundry_door_clear"] = laundry_clear
    report["arch_checks"] = arch

    with open(os.path.join(OUT_DIR, "inspection_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print("AUDIT_COMPLETE:", json.dumps({
        "sha256": report["sha256"],
        "unparented": len(report["unparented_objects"]),
        "unpacked_imgs": len(report["unpacked_images"]),
        "non_empty_fp": len(report["non_empty_image_filepaths"]),
        "flat_2node": len(report["flat_2node_materials"]),
        "vis_lights": len(report["visible_lights"]),
        "non_manifold": report["non_manifold_edges"],
        "inverted": report["inverted_closed_shells"],
        "mirrored_tex": report["mirrored_tex_panels_count"],
        "sat4": report["sat_4mm"],
        "sat6": report["sat_6mm"],
        "floating_18mm": report["floating_gt_18mm_count"],
        "blocked_struct": report["blocked_glazing_structural_count"],
        "window_furn_blocked": report["window_blocked_by_furniture_count"],
        "sky_leaks": report["sky_leaks_count"],
        "headroom": headroom,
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
    scene.cycles.samples = 48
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

    world = bpy.data.worlds.new("_VerifierSky")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.30
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(215.0)
    sky.air_density = 1.1
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=140.0)
    gme = bpy.data.meshes.new("_VerifierGroundMesh")
    bm.to_mesh(gme); bm.free()
    gobj = bpy.data.objects.new("_VerifierGround", gme)
    gobj.location = (ORIGIN.x + 17.0, ORIGIN.y - 10.0, -0.005)
    gmat = bpy.data.materials.new("_VerifierGroundMat")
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

def render_probe(cam_obj, fname, cam_uvz, tgt_uvz, lens=26.0, exposure=0.0, sun_rot=215.0):
    scene = bpy.context.scene
    scene.view_settings.exposure = exposure
    for n in scene.world.node_tree.nodes:
        if n.type == "TEX_SKY":
            n.sun_rotation = math.radians(sun_rot)
    loc = uvz_to_world(*cam_uvz)
    tgt = uvz_to_world(*tgt_uvz)
    cam_obj.location = loc
    cam_obj.rotation_euler = (tgt - loc).normalized().to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 350.0
    scene.render.filepath = os.path.join(RENDERS_DIR, fname)
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {fname}")

run_audit()
cam = setup_cycles()

# 2 Independent Exterior Probes
render_probe(cam, "r02_v_ext_01_oculus_porch_flag.png", (18.5, -15.5, 5.2), (19.5, 0.0, 5.2), lens=30.0, exposure=0.0, sun_rot=215.0)
render_probe(cam, "r02_v_ext_02_ne_mech_well_byx.png", (17.5, 34.0, 14.5), (17.5, 11.0, 10.5), lens=36.0, exposure=0.0, sun_rot=40.0)

# 7 Independent Interior Probes verifying ALL R01-F03..F06 fixes from inside!
# 1. L0 Laundry looking straight at South door (unblocked!) & North counter
render_probe(cam, "r02_v_int_01_l0_laundry_door_clear.png", (33.8, 13.7, 1.55), (32.0, 8.6, 1.25), lens=20.0, exposure=0.25)
# 2. L0 Commercial Kitchen close-up (shaker doors, drawers, range, fridge, island)
render_probe(cam, "r02_v_int_02_l0_kitchen_shaker_close.png", (25.8, 5.5, 1.65), (19.5, 1.6, 1.30), lens=22.0, exposure=0.25)
# 3. L1 Communal Bath looking straight SOUTH at corridor doorway (u=10.65..11.65) & 3-basin vanity (u=12.15..16.65)
render_probe(cam, "r02_v_int_03_l1_bath_door_vanity.png", (13.2, 13.8, 4.80), (12.4, 8.6, 4.45), lens=20.0, exposure=0.25)
# 4. L1 West Stairwell INSIDE view showing BOTH stair flight AND North fire door headroom!
render_probe(cam, "r02_v_int_04_l1_west_stair_inside.png", (13.6, 1.4, 4.70), (10.9, 3.7, 4.65), lens=18.0, exposure=0.25)
# 5. L1 East-Stair North Quiet Study Alcove (formerly sealed dark void!)
render_probe(cam, "r02_v_int_05_l1_east_alcove_open.png", (23.1, 14.5, 4.80), (26.5, 13.2, 4.45), lens=20.0, exposure=0.25)
# 6. L1 Living Room fireplace firebox close-up (recessed soot brick, grate, embers, split logs, beveled leather sofas)
render_probe(cam, "r02_v_int_06_l1_fireplace_close.png", (22.6, 4.9, 4.65), (27.3, 3.2, 4.35), lens=28.0, exposure=0.25)
# 7. L1 Study SW-3 (L-shaped around Elevator) + L0 AV/IT Server Room check
render_probe(cam, "r02_v_int_07_l1_study_sw3_clear.png", (18.6, 5.6, 4.80), (15.5, 1.2, 4.50), lens=20.0, exposure=0.25)
render_probe(cam, "r02_v_int_08_l0_av_server_room.png", (26.3, 14.4, 1.55), (23.2, 13.0, 1.20), lens=20.0, exposure=0.25)
