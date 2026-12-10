"""Independent Second-Pass Forensic Audit & Verification Probe Renderer for R150 Chauncey Cooperative (review_r01)."""
import bmesh
import bpy
import hashlib
import json
import math
import time
from collections import defaultdict, deque
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path

t0 = time.time()
BASE = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BUILDING_ID = "massing_chauncey_cooperative_fid805"
ASSET_PATH = BASE / "modular" / "buildings" / f"{BUILDING_ID}.blend"
OUT_DIR = BASE / "audit" / BUILDING_ID / "second_pass" / "review_r01"
RENDERS_DIR = OUT_DIR / "renders"
RENDERS_DIR.mkdir(parents=True, exist_ok=True)

sha256 = hashlib.sha256(ASSET_PATH.read_bytes()).hexdigest()
file_size = ASSET_PATH.stat().st_size

bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
scene = bpy.context.scene

# 1. Contract & datablock check
top_colls = list(scene.collection.children)
target_coll = bpy.data.collections.get(f"Asset_{BUILDING_ID}")
root_obj = bpy.data.objects.get(f"AssetRoot_{BUILDING_ID}") or bpy.data.objects.get("AssetRoot")
all_objs = list(bpy.data.objects)
meshes = [o for o in all_objs if o.type == "MESH"]
lights = [o for o in all_objs if o.type == "LIGHT"]

coll_all_names = set(o.name for o in target_coll.all_objects) if target_coll else set()
stray_objs = [o.name for o in all_objs if o.name not in coll_all_names]
sole_collection_ok = (len(top_colls) == 1 and top_colls[0] == target_coll)
unparented = [o.name for o in all_objs if o != root_obj and o.parent != root_obj]
cameras = [o.name for o in all_objs if o.type == "CAMERA"]
fonts = [o.name for o in all_objs if o.type == "FONT"]
curves = [o.name for o in all_objs if o.type == "CURVE"]
font_dbs = [f.name for f in bpy.data.fonts if f.name != "Bfont Regular"]
ext_libs = [l.filepath for l in bpy.data.libraries]
visible_lights = [l.name for l in lights if l.visible_camera]

root_custom_props = {}
if root_obj:
    for k in root_obj.keys():
        if k != "_RNA_UI":
            v = root_obj[k]
            root_custom_props[k] = v if isinstance(v, (int, float, str, bool)) else str(v)

packed_imgs = []
unpacked_imgs = []
bad_img_paths = []
for img in bpy.data.images:
    if img.name == "Render Result" or img.source == "VIEWER":
        continue
    fp = img.filepath or ""
    pfs = [pf.filepath or "" for pf in getattr(img, "packed_files", [])]
    if img.packed_file is not None:
        packed_imgs.append({"name": img.name, "size": list(img.size), "filepath": fp, "packed_filepaths": pfs})
    else:
        unpacked_imgs.append({"name": img.name, "filepath": fp})
    for check_p in [fp] + pfs:
        if any(tok in check_p for tok in ("/Users/", "/tmp/", "/var/", "C:\\", "D:\\")):
            bad_img_paths.append({"image": img.name, "path": check_p})

# 2. Material audit (including clapboard shader inspection)
flat_2node = []
bump_mats = 0
brick_obj_coord = []
wave_wood_mats = []
clapboard_shaders = {}

for mat in bpy.data.materials:
    if mat.name == "Dots Stroke":
        continue
    if not mat.use_nodes or not mat.node_tree:
        flat_2node.append(mat.name)
        continue
    nodes = list(mat.node_tree.nodes)
    links = list(mat.node_tree.links)
    if len(nodes) <= 2:
        flat_2node.append(mat.name)
    if any(n.type in ("BUMP", "NORMAL_MAP") for n in nodes):
        bump_mats += 1
    for n in nodes:
        if n.type == "TEX_BRICK":
            vec_in = n.inputs.get("Vector")
            if vec_in and vec_in.is_linked:
                src_node = vec_in.links[0].from_node
                src_sock = vec_in.links[0].from_socket.name
                if src_node.type == "TEX_COORD" and src_sock == "Object":
                    brick_obj_coord.append(mat.name)
                elif src_node.type == "MAPPING":
                    m_in = src_node.inputs.get("Vector")
                    if m_in and m_in.is_linked and m_in.links[0].from_node.type == "TEX_COORD" and m_in.links[0].from_socket.name == "Object":
                        brick_obj_coord.append(mat.name)
        if n.type == "TEX_WAVE" and any(w in mat.name.lower() for w in ("wood", "oak", "walnut", "timber", "pine", "floor", "stair", "cabinet", "trim")):
            wave_wood_mats.append(mat.name)
    if any(w in mat.name.lower() for w in ("clapboard", "siding", "white_wall")):
        clapboard_shaders[mat.name] = [
            {"type": n.type, "name": n.name} for n in nodes
        ]

# 3. Geometry stats, bounds, non-manifold, closed shells, UV mirror, triangle extraction
min_v = Vector((1e9, 1e9, 1e9))
max_v = Vector((-1e9, -1e9, -1e9))
total_verts = 0
total_polys = 0
non_manifold_edges = 0
mesh_summary = []

all_tris = []  # (p0, p1, p2, normal, d, mat_name, obj_name, aabb_min, aabb_max)
islands = []   # (obj_name, mat_names, verts_w, tris_local, aabb_min, aabb_max, is_closed, signed_vol)
mirrored_uv_faces = 0
total_img_uv_faces = 0
img_mat_names = set()
for mat in bpy.data.materials:
    if mat.use_nodes and mat.node_tree and any(n.type == "TEX_IMAGE" for n in mat.node_tree.nodes):
        img_mat_names.add(mat.name)

depsgraph = bpy.context.evaluated_depsgraph_get()
for obj in meshes:
    eval_obj = obj.evaluated_get(depsgraph)
    me = eval_obj.to_mesh()
    mw = obj.matrix_world
    total_verts += len(me.vertices)
    total_polys += len(me.polygons)

    o_min = Vector((1e9, 1e9, 1e9))
    o_max = Vector((-1e9, -1e9, -1e9))
    for v in me.vertices:
        wv = mw @ v.co
        for i in range(3):
            if wv[i] < min_v[i]: min_v[i] = wv[i]
            if wv[i] > max_v[i]: max_v[i] = wv[i]
            if wv[i] < o_min[i]: o_min[i] = wv[i]
            if wv[i] > o_max[i]: o_max[i] = wv[i]
    mesh_summary.append({
        "name": obj.name,
        "verts": len(me.vertices),
        "polys": len(me.polygons),
        "bounds_min": [round(o_min.x, 4), round(o_min.y, 4), round(o_min.z, 4)],
        "bounds_max": [round(o_max.x, 4), round(o_max.y, 4), round(o_max.z, 4)],
    })

    bm = bmesh.new()
    bm.from_mesh(me)
    bm.transform(mw)
    bm.verts.ensure_lookup_table()
    bm.edges.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    for e in bm.edges:
        if not e.is_manifold:
            non_manifold_edges += 1

    # Mirrored UVs on image-textured faces
    uv_layer = bm.loops.layers.uv.active
    if uv_layer:
        for f in bm.faces:
            mat = obj.data.materials[f.material_index] if f.material_index < len(obj.data.materials) else None
            if mat and mat.name in img_mat_names:
                total_img_uv_faces += 1
                uvs = [l[uv_layer].uv for l in f.loops]
                area2 = 0.0
                for i in range(len(uvs)):
                    u0 = uvs[i]; u1 = uvs[(i + 1) % len(uvs)]
                    area2 += u0.x * u1.y - u1.x * u0.y
                if area2 < -1e-7:
                    mirrored_uv_faces += 1

    # Connected components (islands)
    visited = set()
    for f in bm.faces:
        if f.index in visited:
            continue
        comp_faces = []
        q = deque([f])
        visited.add(f.index)
        while q:
            cur = q.popleft()
            comp_faces.append(cur)
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf.index not in visited:
                        visited.add(nf.index)
                        q.append(nf)
        comp_verts = {}
        verts_list = []
        tris_local = []
        is_closed = True
        edge_seen = set()
        mats_used = set()
        imin = Vector((1e9, 1e9, 1e9))
        imax = Vector((-1e9, -1e9, -1e9))
        for cf in comp_faces:
            mat = obj.data.materials[cf.material_index] if cf.material_index < len(obj.data.materials) else None
            mats_used.add(mat.name if mat else "NONE")
            for e in cf.edges:
                if e.index not in edge_seen:
                    edge_seen.add(e.index)
                    if len(e.link_faces) != 2:
                        is_closed = False
            vids = []
            for v in cf.verts:
                if v.index not in comp_verts:
                    comp_verts[v.index] = len(verts_list)
                    co = v.co.copy()
                    verts_list.append(co)
                    for k in range(3):
                        if co[k] < imin[k]: imin[k] = co[k]
                        if co[k] > imax[k]: imax[k] = co[k]
                vids.append(comp_verts[v.index])
            for k in range(1, len(vids) - 1):
                tris_local.append((vids[0], vids[k], vids[k + 1]))

        signed_vol = 0.0
        if is_closed and verts_list:
            c_pt = sum(verts_list, Vector((0.0, 0.0, 0.0))) / len(verts_list)
            for i0, i1, i2 in tris_local:
                v0 = verts_list[i0] - c_pt
                v1 = verts_list[i1] - c_pt
                v2 = verts_list[i2] - c_pt
                signed_vol += v0.dot(v1.cross(v2)) / 6.0

        islands.append({
            "obj": obj.name,
            "mats": sorted(mats_used),
            "verts": verts_list,
            "tris": tris_local,
            "min": imin,
            "max": imax,
            "is_closed": is_closed,
            "signed_vol": signed_vol,
        })

    # Extract triangulated world-space triangles for SAT
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for f in bm.faces:
        if len(f.verts) != 3:
            continue
        p0, p1, p2 = f.verts[0].co.copy(), f.verts[1].co.copy(), f.verts[2].co.copy()
        n = (p1 - p0).cross(p2 - p0)
        area2 = n.length
        if area2 < 1e-8:
            continue
        n /= area2
        d = n.dot(p0)
        mat = obj.data.materials[f.material_index] if f.material_index < len(obj.data.materials) else None
        mname = mat.name if mat else "NONE"
        tmin = Vector((min(p0.x, p1.x, p2.x), min(p0.y, p1.y, p2.y), min(p0.z, p1.z, p2.z)))
        tmax = Vector((max(p0.x, p1.x, p2.x), max(p0.y, p1.y, p2.y), max(p0.z, p1.z, p2.z)))
        all_tris.append((p0, p1, p2, n, d, mname, obj.name, tmin, tmax))

    bm.free()
    eval_obj.to_mesh_clear()

# 4. Strict 3-Category Plane-Bucketed Exact 2D-Clipped SAT at 4mm & 6mm (>= 0.1 cm^2)
def tri_overlap_area_2d(poly_a, poly_b):
    def clip(subject, cp1, cp2):
        out = []
        if not subject:
            return out
        s = subject[-1]
        for e in subject:
            e_in = (cp2[0] - cp1[0]) * (e[1] - cp1[1]) - (cp2[1] - cp1[1]) * (e[0] - cp1[0]) >= -1e-9
            s_in = (cp2[0] - cp1[0]) * (s[1] - cp1[1]) - (cp2[1] - cp1[1]) * (s[0] - cp1[0]) >= -1e-9
            if e_in:
                if not s_in:
                    dc = (cp1[0] - cp2[0], cp1[1] - cp2[1])
                    dp = (s[0] - e[0], s[1] - e[1])
                    n1 = cp1[0] * cp2[1] - cp1[1] * cp2[0]
                    n2 = s[0] * e[1] - s[1] * e[0]
                    denom = dc[0] * dp[1] - dc[1] * dp[0]
                    if abs(denom) > 1e-12:
                        out.append(((n1 * dp[0] - n2 * dc[0]) / denom, (n1 * dp[1] - n2 * dc[1]) / denom))
                out.append(e)
            elif s_in:
                dc = (cp1[0] - cp2[0], cp1[1] - cp2[1])
                dp = (s[0] - e[0], s[1] - e[1])
                n1 = cp1[0] * cp2[1] - cp1[1] * cp2[0]
                n2 = s[0] * e[1] - s[1] * e[0]
                denom = dc[0] * dp[1] - dc[1] * dp[0]
                if abs(denom) > 1e-12:
                    out.append(((n1 * dp[0] - n2 * dc[0]) / denom, (n1 * dp[1] - n2 * dc[1]) / denom))
            s = e
        return out

    def ensure_ccw(p):
        a = 0.0
        for i in range(len(p)):
            a += p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1]
        return p if a >= 0 else list(reversed(p))

    res = ensure_ccw(poly_a)
    clip_p = ensure_ccw(poly_b)
    for i in range(len(clip_p)):
        res = clip(res, clip_p[i], clip_p[(i + 1) % len(clip_p)])
        if not res:
            return 0.0
    area2 = 0.0
    for i in range(len(res)):
        area2 += res[i][0] * res[(i + 1) % len(res)][1] - res[(i + 1) % len(res)][0] * res[i][1]
    return abs(area2) * 0.5

def run_sat(tol_mm):
    tol = tol_mm / 1000.0
    buckets = defaultdict(list)
    for idx, t in enumerate(all_tris):
        n = t[3]
        if n.x < -1e-4 or (abs(n.x) <= 1e-4 and n.y < -1e-4) or (abs(n.x) <= 1e-4 and abs(n.y) <= 1e-4 and n.z < 0):
            cn = -n
            cd = -t[4]
        else:
            cn = n
            cd = t[4]
        key = (int(round(cn.x * 20)), int(round(cn.y * 20)), int(round(cn.z * 20)), int(math.floor(cd / (tol * 2.0))))
        buckets[key].append(idx)

    seen_pairs = set()
    diff_mat = 0
    cross_obj = 0
    same_obj = 0
    opp_norm = 0
    samples = []

    for (kx, ky, kz, kd), idxs in buckets.items():
        cand = idxs + buckets.get((kx, ky, kz, kd + 1), [])
        n_c = len(cand)
        if n_c < 2:
            continue
        cand_sorted = sorted(cand, key=lambda i: all_tris[i][7].x)
        for ii in range(n_c):
            ia = cand_sorted[ii]
            ta = all_tris[ia]
            ax_max = ta[8].x + tol
            for jj in range(ii + 1, n_c):
                ib = cand_sorted[jj]
                tb = all_tris[ib]
                if tb[7].x > ax_max:
                    break
                if ta[8].y + tol < tb[7].y or tb[8].y + tol < ta[7].y:
                    continue
                if ta[8].z + tol < tb[7].z or tb[8].z + tol < ta[7].z:
                    continue
                pair = (ia, ib) if ia < ib else (ib, ia)
                if pair in seen_pairs:
                    continue
                seen_pairs.add(pair)
                dot = ta[3].dot(tb[3])
                if abs(dot) < 0.994:
                    continue
                dist = abs(ta[3].dot(tb[0]) - ta[4])
                if dist > tol:
                    continue
                # Project to 2D on dominant axis
                an = (abs(ta[3].x), abs(ta[3].y), abs(ta[3].z))
                if an[0] >= an[1] and an[0] >= an[2]:
                    pa = [(ta[0].y, ta[0].z), (ta[1].y, ta[1].z), (ta[2].y, ta[2].z)]
                    pb = [(tb[0].y, tb[0].z), (tb[1].y, tb[1].z), (tb[2].y, tb[2].z)]
                    scale = 1.0 / max(an[0], 1e-6)
                elif an[1] >= an[2]:
                    pa = [(ta[0].x, ta[0].z), (ta[1].x, ta[1].z), (ta[2].x, ta[2].z)]
                    pb = [(tb[0].x, tb[0].z), (tb[1].x, tb[1].z), (tb[2].x, tb[2].z)]
                    scale = 1.0 / max(an[1], 1e-6)
                else:
                    pa = [(ta[0].x, ta[0].y), (ta[1].x, ta[1].y), (ta[2].x, ta[2].y)]
                    pb = [(tb[0].x, tb[0].y), (tb[1].x, tb[1].y), (tb[2].x, tb[2].y)]
                    scale = 1.0 / max(an[2], 1e-6)
                ov_area = tri_overlap_area_2d(pa, pb) * scale
                if ov_area < 1e-5:  # 0.1 cm^2
                    continue
                if dot < 0:
                    opp_norm += 1
                    continue
                if ta[5] != tb[5]:
                    diff_mat += 1
                    cat = "diff_mat"
                elif ta[6] != tb[6]:
                    cross_obj += 1
                    cat = "cross_obj"
                else:
                    same_obj += 1
                    cat = "same_obj"
                if len(samples) < 20:
                    samples.append({
                        "cat": cat,
                        "obj_a": ta[6], "mat_a": ta[5],
                        "obj_b": tb[6], "mat_b": tb[5],
                        "dist_mm": round(dist * 1000.0, 2),
                        "area_cm2": round(ov_area * 10000.0, 2),
                        "pos": [round((ta[0].x + tb[0].x) * 0.5, 3), round((ta[0].y + tb[0].y) * 0.5, 3), round((ta[0].z + tb[0].z) * 0.5, 3)],
                    })
    return {
        "diff_mat_same_normal": diff_mat,
        "cross_obj_same_mat_same_normal": cross_obj,
        "same_obj_same_mat_same_normal": same_obj,
        "opp_normal_total": opp_norm,
        "samples": samples,
    }

sat_4mm = run_sat(4.0)
sat_6mm = run_sat(6.0)

# 5. Closed-shell winding
closed_shells = [isl for isl in islands if isl["is_closed"]]
inverted = [
    {
        "obj": isl["obj"], "mats": isl["mats"], "vol": round(isl["signed_vol"], 6),
        "center": [round((isl["min"][k] + isl["max"][k]) * 0.5, 3) for k in range(3)],
    }
    for isl in closed_shells if isl["signed_vol"] < -1e-7
]

# 6. Symmetric surface-to-surface BVH Component-Graph BFS floating (18mm & 25mm)
island_bvhs = [BVHTree.FromPolygons(isl["verts"], isl["tris"]) for isl in islands]

def run_floating_bfs(tol_mm, ground_z=0.12):
    tol = tol_mm / 1000.0
    n_isl = len(islands)
    grounded = [False] * n_isl
    q = deque()
    for i, isl in enumerate(islands):
        if isl["min"].z <= ground_z:
            grounded[i] = True
            q.append(i)

    # Spatial grid acceleration
    cell = 0.5
    grid = defaultdict(list)
    for i, isl in enumerate(islands):
        x0 = int(math.floor((isl["min"].x - tol) / cell))
        x1 = int(math.floor((isl["max"].x + tol) / cell))
        y0 = int(math.floor((isl["min"].y - tol) / cell))
        y1 = int(math.floor((isl["max"].y + tol) / cell))
        z0 = int(math.floor((isl["min"].z - tol) / cell))
        z1 = int(math.floor((isl["max"].z + tol) / cell))
        for cx in range(x0, x1 + 1):
            for cy in range(y0, y1 + 1):
                for cz in range(z0, z1 + 1):
                    grid[(cx, cy, cz)].append(i)

    def isl_touch(i, j):
        a = islands[i]; b = islands[j]
        if a["max"].x + tol < b["min"].x or b["max"].x + tol < a["min"].x: return False
        if a["max"].y + tol < b["min"].y or b["max"].y + tol < a["min"].y: return False
        if a["max"].z + tol < b["min"].z or b["max"].z + tol < a["min"].z: return False
        if island_bvhs[i].overlap(island_bvhs[j]):
            return True
        # Symmetric vertex + edge-midpoint + face-centroid surface-to-surface distance
        for src, dst_bvh in ((a, island_bvhs[j]), (b, island_bvhs[i])):
            for v in src["verts"]:
                loc, norm, idx, d = dst_bvh.find_nearest(v, tol)
                if loc is not None and d <= tol:
                    return True
            for i0, i1, i2 in src["tris"]:
                v0, v1, v2 = src["verts"][i0], src["verts"][i1], src["verts"][i2]
                for pt in ((v0 + v1) * 0.5, (v1 + v2) * 0.5, (v2 + v0) * 0.5, (v0 + v1 + v2) / 3.0):
                    loc, norm, idx, d = dst_bvh.find_nearest(pt, tol)
                    if loc is not None and d <= tol:
                        return True
        return False

    while q:
        u = q.popleft()
        isl = islands[u]
        x0 = int(math.floor((isl["min"].x - tol) / cell))
        x1 = int(math.floor((isl["max"].x + tol) / cell))
        y0 = int(math.floor((isl["min"].y - tol) / cell))
        y1 = int(math.floor((isl["max"].y + tol) / cell))
        z0 = int(math.floor((isl["min"].z - tol) / cell))
        z1 = int(math.floor((isl["max"].z + tol) / cell))
        cands = set()
        for cx in range(x0, x1 + 1):
            for cy in range(y0, y1 + 1):
                for cz in range(z0, z1 + 1):
                    for v in grid[(cx, cy, cz)]:
                        if not grounded[v]:
                            cands.add(v)
        for v in cands:
            if isl_touch(u, v):
                grounded[v] = True
                q.append(v)

    floating = []
    for i, g in enumerate(grounded):
        if not g:
            isl = islands[i]
            floating.append({
                "obj": isl["obj"], "mats": isl["mats"],
                "min": [round(isl["min"][k], 3) for k in range(3)],
                "max": [round(isl["max"][k], 3) for k in range(3)],
            })
    return {
        "tol_mm": tol_mm,
        "ground_z": ground_z,
        "total_islands": n_isl,
        "grounded_count": sum(grounded),
        "floating_count": len(floating),
        "samples": floating[:40],
    }

fl_18 = run_floating_bfs(18.0, 0.12)
fl_25 = run_floating_bfs(25.0, 0.025)

# 7. Forensic R150-Specific Architectural Checks!
# Build full-scene opaque BVH (excluding glass) + per-object BVH for doorway/oval/sky/fire-escape checks
scene_verts = []
scene_tris = []
scene_meta = []  # (obj_name, mat_name)
glass_tris_oval = []

for obj in meshes:
    eval_obj = obj.evaluated_get(depsgraph)
    me = eval_obj.to_mesh()
    mw = obj.matrix_world
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.transform(mw)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    base_idx = len(scene_verts)
    for v in bm.verts:
        scene_verts.append(v.co.copy())
    for f in bm.faces:
        if len(f.verts) != 3:
            continue
        mat = obj.data.materials[f.material_index] if f.material_index < len(obj.data.materials) else None
        mname = mat.name if mat else "NONE"
        if "glass" in mname.lower():
            c = (f.verts[0].co + f.verts[1].co + f.verts[2].co) / 3.0
            if -5.0 < c.x < -3.8 and c.y > 2.8 and 2.8 < c.z < 4.1:
                glass_tris_oval.append(c)
            continue
        scene_tris.append((base_idx + f.verts[0].index, base_idx + f.verts[1].index, base_idx + f.verts[2].index))
        scene_meta.append((obj.name, mname))
    bm.free()
    eval_obj.to_mesh_clear()

opaque_bvh = BVHTree.FromPolygons(scene_verts, scene_tris)

def ray_check(p1, p2):
    v1 = Vector(p1); v2 = Vector(p2)
    d = v2 - v1; dist = d.length
    loc, norm, idx, hd = opaque_bvh.ray_cast(v1, d.normalized(), dist)
    if loc is None:
        return {"clear": True}
    return {
        "clear": False,
        "hit_dist_m": round(hd, 3),
        "hit_pos": [round(loc.x, 3), round(loc.y, 3), round(loc.z, 3)],
        "hit_obj": scene_meta[idx][0],
        "hit_mat": scene_meta[idx][1],
    }

# A) Check 1F / 2F doorway connectivity (horizontal sweep across partition walls)
def scan_wall_doorway(fixed_axis, fixed_val, span_range, z_val=1.6, step=0.15):
    """Scan across a wall at fixed_axis=fixed_val over span_range to find clear openings >= 0.6m wide."""
    open_pts = []
    cur = span_range[0]
    while cur <= span_range[1] + 1e-6:
        if fixed_axis == "x":
            r = ray_check((fixed_val - 0.5, cur, z_val), (fixed_val + 0.5, cur, z_val))
        else:
            r = ray_check((cur, fixed_val - 0.5, z_val), (cur, fixed_val + 0.5, z_val))
        if r["clear"]:
            open_pts.append(round(cur, 2))
        cur += step
    return {"open_count": len(open_pts), "open_coords": open_pts}

doorway_audit = {
    "1F_hall_to_kitchen_X_neg2": scan_wall_doorway("x", -2.0, (-2.5, 1.3), z_val=1.6),
    "1F_hall_to_halfbath_Y_pos1_3": scan_wall_doorway("y", 1.3, (-1.9, 0.5), z_val=1.6),
    "1F_hall_to_halfbath_X_pos0_6": scan_wall_doorway("x", 0.6, (1.4, 3.1), z_val=1.6),
    "1F_hall_to_living_X_pos2_85_z1_6": scan_wall_doorway("x", 2.85, (-1.8, 1.8), z_val=1.6),
    "1F_hall_to_living_X_pos2_85_z1_1_sofa": scan_wall_doorway("x", 2.85, (-1.8, 1.8), z_val=1.1),
    "1F_mudroom_to_study_X_neg6_4": scan_wall_doorway("x", -6.4, (-5.4, -2.7), z_val=1.6),
    "1F_mudroom_to_pantry_Y_neg2_55": scan_wall_doorway("y", -2.55, (-8.8, -6.5), z_val=1.6),
    "1F_kitchen_to_study_Y_neg2_6": scan_wall_doorway("y", -2.6, (-7.7, -2.1), z_val=1.6),
    "1F_kitchen_to_pantry_X_neg7_9": scan_wall_doorway("x", -7.9, (-2.4, 1.1), z_val=1.6),
    "1F_foyer_to_chapter_Y_neg3_4": scan_wall_doorway("y", -3.4, (-1.9, 7.4), z_val=1.6),
    "2F_hall_to_bath_Y_pos0_1": scan_wall_doorway("y", 0.1, (0.5, 2.7), z_val=4.8),
    "2F_hall_to_frup_X_pos2_85": scan_wall_doorway("x", 2.85, (-5.0, 1.8), z_val=4.8),
    "2F_hall_to_room2_Y_neg2_0": scan_wall_doorway("y", -2.0, (-1.8, 2.7), z_val=4.8),
    "2F_hall_to_room3_Y_neg2_0": scan_wall_doorway("y", -2.0, (-7.7, -2.0), z_val=4.8),
    "2F_hall_to_room4_X_neg5_6": scan_wall_doorway("x", -5.6, (-1.9, 3.1), z_val=4.8),
    "2F_hall_to_room5_Y_pos0_1": scan_wall_doorway("y", 0.1, (-2.8, 0.3), z_val=4.8),
}

# B) Check N-OVAL window inward occlusion (rays from just outside N-OVAL inward -Y by 1.2 m)
oval_rays_total = 0
oval_rays_blocked = 0
oval_block_samples = []
if glass_tris_oval:
    cx = sum(p.x for p in glass_tris_oval) / len(glass_tris_oval)
    cy = max(p.y for p in glass_tris_oval)
    cz = sum(p.z for p in glass_tris_oval) / len(glass_tris_oval)
    for dx in (-0.18, -0.09, 0.0, 0.09, 0.18):
        for dz in (-0.28, -0.14, 0.0, 0.14, 0.28):
            if (dx / 0.24) ** 2 + (dz / 0.36) ** 2 <= 0.85:
                oval_rays_total += 1
                res = ray_check((cx + dx, cy + 0.05, cz + dz), (cx + dx, cy - 1.0, cz + dz))
                if not res["clear"]:
                    oval_rays_blocked += 1
                    if len(oval_block_samples) < 8:
                        oval_block_samples.append({"dx": dx, "dz": dz, **res})

# C) Check South Fire Escape lowest Z
fire_escape_min_z = 1e9
fire_escape_obj_name = None
for isl in islands:
    if any("fire" in m.lower() or "iron" in m.lower() or "black_steel" in m.lower() or "metal_black" in m.lower() for m in isl["mats"]) and isl["min"].y < -6.3:
        if isl["min"].z < fire_escape_min_z:
            fire_escape_min_z = isl["min"].z
            fire_escape_obj_name = isl["obj"]

# D) Check NE roof valley seam sky leaks from 3F attic
attic_sky_leaks = []
for ax in (0.5, 1.2, 1.8, 2.4, 3.0, 4.0):
    for ay in (-1.5, -0.5, 0.5, 1.2):
        for ang_deg in range(0, 360, 45):
            ang = math.radians(ang_deg)
            for elev_deg in (25, 45, 65, 85):
                el = math.radians(elev_deg)
                d = Vector((math.cos(el) * math.cos(ang), math.cos(el) * math.sin(ang), math.sin(el)))
                loc, norm, idx, hd = opaque_bvh.ray_cast(Vector((ax, ay, 8.6)), d, 20.0)
                if loc is None:
                    attic_sky_leaks.append({"orig": [ax, ay, 8.6], "dir": [round(d.x, 2), round(d.y, 2), round(d.z, 2)]})

report = {
    "building_id": BUILDING_ID,
    "asset_path": str(ASSET_PATH),
    "asset_sha256": sha256,
    "file_size_bytes": file_size,
    "blender_version": bpy.app.version_string,
    "elapsed_audit_s": round(time.time() - t0, 2),
    "contract": {
        "scene_name": scene.name,
        "sole_collection_ok": sole_collection_ok,
        "root_name": root_obj.name if root_obj else None,
        "root_ok": root_obj is not None and tuple(round(v, 5) for v in root_obj.location) == (0.0, 0.0, 0.0),
        "root_custom_props": root_custom_props,
        "object_count": len(all_objs),
        "mesh_count": len(meshes),
        "light_count": len(lights),
        "total_verts": total_verts,
        "total_polys": total_polys,
        "non_manifold_edges": non_manifold_edges,
        "stray_objects": stray_objs,
        "unparented_objects": unparented,
        "camera_objects": cameras,
        "font_objects": fonts,
        "curve_objects": curves,
        "font_datablocks": font_dbs,
        "external_libraries": ext_libs,
        "visible_camera_lights": visible_lights,
        "packed_images": packed_imgs,
        "unpacked_images": unpacked_imgs,
        "bad_packed_image_paths": bad_img_paths,
        "mesh_summary": mesh_summary,
    },
    "bounds_local_m": {
        "x": [round(min_v.x, 4), round(max_v.x, 4)],
        "y": [round(min_v.y, 4), round(max_v.y, 4)],
        "z": [round(min_v.z, 4), round(max_v.z, 4)],
        "size": [round(max_v.x - min_v.x, 4), round(max_v.y - min_v.y, 4), round(max_v.z - min_v.z, 4)],
    },
    "materials": {
        "total_materials": len([m for m in bpy.data.materials if m.name != "Dots Stroke"]),
        "flat_2node_count": len(flat_2node),
        "flat_2node_names": flat_2node,
        "bump_material_count": bump_mats,
        "brick_tex_object_coord_materials": sorted(set(brick_obj_coord)),
        "wave_wood_materials": sorted(set(wave_wood_mats)),
        "clapboard_shaders": clapboard_shaders,
    },
    "sat_coplanar_audit": {
        "triangles_evaluated": len(all_tris),
        "4mm": sat_4mm,
        "6mm": sat_6mm,
    },
    "closed_shells_audit": {
        "total_closed_shells": len(closed_shells),
        "inverted_count": len(inverted),
        "samples": inverted[:20],
    },
    "floating_audit": {
        "18mm_ground_12cm": fl_18,
        "25mm_ground_2_5cm": fl_25,
    },
    "uv_mirror_audit": {
        "image_materials": sorted(img_mat_names),
        "total_image_textured_faces": total_img_uv_faces,
        "mirrored_uv_face_count": mirrored_uv_faces,
    },
    "forensic_r150_checks": {
        "doorway_connectivity": doorway_audit,
        "oval_window_inward_blockage": {
            "total_rays": oval_rays_total,
            "blocked_rays": oval_rays_blocked,
            "samples": oval_block_samples,
        },
        "south_fire_escape_min_z_m": round(fire_escape_min_z, 3) if fire_escape_min_z < 1e8 else None,
        "south_fire_escape_obj": fire_escape_obj_name,
        "attic_sky_leaks_count": len(attic_sky_leaks),
        "attic_sky_leaks_samples": attic_sky_leaks[:12],
    },
}

(OUT_DIR / "inspection_report.json").write_text(json.dumps(report, indent=2))
print("AUDIT SUMMARY:", json.dumps({
    "sha256": sha256[:16],
    "sat4": [sat_4mm["diff_mat_same_normal"], sat_4mm["cross_obj_same_mat_same_normal"], sat_4mm["same_obj_same_mat_same_normal"]],
    "sat6": [sat_6mm["diff_mat_same_normal"], sat_6mm["cross_obj_same_mat_same_normal"], sat_6mm["same_obj_same_mat_same_normal"]],
    "non_manifold": non_manifold_edges,
    "inverted": len(inverted),
    "floating_18mm": fl_18["floating_count"],
    "floating_25mm": fl_25["floating_count"],
    "mirrored_uvs": mirrored_uv_faces,
    "bad_img_paths": bad_img_paths,
    "oval_blocked": f"{oval_rays_blocked}/{oval_rays_total}",
    "fire_escape_min_z": report["forensic_r150_checks"]["south_fire_escape_min_z_m"],
    "attic_sky_leaks": len(attic_sky_leaks),
}, indent=2))

# 8. Render 8 Independent Cycles Metal GPU Verification Probes!
scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "METAL"; prefs.get_devices()
gpu_ok = False
for d in prefs.devices:
    if d.type == "METAL": d.use = True; gpu_ok = True
scene.cycles.device = "GPU" if gpu_ok else "CPU"
scene.cycles.use_denoising = True
scene.cycles.samples = 48
scene.render.resolution_x = 1280; scene.render.resolution_y = 800
scene.render.image_settings.file_format = "PNG"; scene.view_settings.view_transform = "AgX"

w = bpy.data.worlds.new("VerifierWorld"); scene.world = w; nt = w.node_tree; nt.nodes.clear()
bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 0.85
sky = nt.nodes.new("ShaderNodeTexSky"); sky.sky_type = "MULTIPLE_SCATTERING"
sky.sun_elevation = math.radians(36); sky.sun_rotation = math.radians(140)
out = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(sky.outputs["Color"], bg.inputs["Color"]); nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

bpy.ops.mesh.primitive_plane_add(size=140, location=(0.0, 0.0, -0.02))
gp = bpy.context.active_object; gp.name = "_VerifierGround"
gmat = bpy.data.materials.new("_VerifierGroundMat")
gmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.26, 0.34, 0.21, 1.0)
gmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
gp.data.materials.append(gmat)

cam_data = bpy.data.cameras.new("_VerifierCam")
cam_obj = bpy.data.objects.new("_VerifierCam", cam_data)
scene.collection.objects.link(cam_obj); scene.camera = cam_obj

def render_probe(fname, loc, tgt, lens=32.0, sun_rot_deg=140.0, samples=48):
    sky.sun_rotation = math.radians(sun_rot_deg)
    scene.cycles.samples = samples
    cam_data.lens = lens
    lv = Vector(loc); tv = Vector(tgt)
    cam_obj.location = lv
    cam_obj.rotation_euler = (tv - lv).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(RENDERS_DIR / fname)
    bpy.ops.render.render(write_still=True)
    print(f"Rendered {fname} (GPU={gpu_ok})")

probes = [
    ("r01_probe_ext_01_ne_roof_valley_seam.png", (7.5, 9.5, 14.5), (1.6, 0.5, 10.6), 42.0, 125.0, 48),
    ("r01_probe_ext_02_south_fire_escape_lower.png", (-4.5, -13.5, 2.2), (0.5, -6.5, 2.6), 34.0, 210.0, 48),
    ("r01_probe_ext_03_front_porch_shrubs_sign.png", (17.5, 4.5, 1.9), (9.5, -1.5, 1.8), 36.0, 125.0, 48),
    ("r01_probe_int_01_living_sofa_blocks_arch.png", (1.2, -0.5, 1.9), (5.5, 0.2, 1.5), 24.0, 125.0, 64),
    ("r01_probe_int_02_stair_blocks_oval_window.png", (-4.8, 0.5, 2.5), (-3.8, 3.2, 3.2), 22.0, 125.0, 64),
    ("r01_probe_int_03_chapter_mural_slab_ceiling.png", (2.6, -5.6, 2.1), (-1.2, -3.5, 2.4), 24.0, 210.0, 64),
    ("r01_probe_int_04_kitchen_island_hall_wall.png", (-6.8, -1.8, 2.1), (-4.0, 2.2, 2.0), 22.0, 125.0, 64),
    ("r01_probe_int_05_attic_partition_roof_gap.png", (4.5, -1.5, 8.8), (0.0, -1.5, 9.2), 26.0, 125.0, 64),
]

for fname, loc, tgt, lens, srot, smp in probes:
    render_probe(fname, loc, tgt, lens=lens, sun_rot_deg=srot, samples=smp)
