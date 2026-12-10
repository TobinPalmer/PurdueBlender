"""Independent Second-Pass Technical Audit & Verification Probe Renderer for R138 HLAB (review_r01)."""
import bmesh
import bpy
import hashlib
import json
import math
import time
from collections import defaultdict, deque
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path

t0 = time.time()
BASE = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BUILDING_ID = "ray_w_herrick_laboratories"
ASSET_PATH = BASE / "modular" / "buildings" / f"{BUILDING_ID}.blend"
OUT_DIR = BASE / "audit" / BUILDING_ID / "second_pass" / "review_r01"
RENDERS_DIR = OUT_DIR / "renders"
RENDERS_DIR.mkdir(parents=True, exist_ok=True)

sha256 = hashlib.sha256(ASSET_PATH.read_bytes()).hexdigest()
file_size = ASSET_PATH.stat().st_size

bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
depsgraph = bpy.context.evaluated_depsgraph_get()

# 1. Contract & datablock check
scene = bpy.context.scene
top_colls = list(scene.collection.children)
target_coll = bpy.data.collections.get(f"Asset_{BUILDING_ID}")
root_obj = bpy.data.objects.get(f"AssetRoot_{BUILDING_ID}")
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

massing_dbs = []
for attr in ["objects", "meshes", "collections", "materials", "images", "scenes", "lights"]:
    for item in getattr(bpy.data, attr):
        if "massing" in item.name.lower():
            massing_dbs.append(f"{attr}:{item.name}")

visible_lights = []
for l in lights:
    if any([l.visible_camera, l.visible_diffuse, l.visible_glossy, l.visible_transmission, l.visible_volume_scatter, l.visible_shadow]):
        # Note: diffuse/glossy can be true for lighting; check camera/glossy/transmission!
        pass
    if l.visible_camera:
        visible_lights.append({"name": l.name, "camera": l.visible_camera, "glossy": l.visible_glossy, "transmission": l.visible_transmission})

packed_imgs = []
unpacked_imgs = []
bad_img_paths = []
for img in bpy.data.images:
    if img.name == "Render Result" or img.source == "VIEWER":
        continue
    fp = img.filepath or ""
    if img.packed_file is not None:
        packed_imgs.append({"name": img.name, "size": list(img.size), "filepath": fp})
    else:
        unpacked_imgs.append({"name": img.name, "filepath": fp})
    if fp and ("/tmp" in fp or fp.startswith("/") or ":\\" in fp):
        bad_img_paths.append({"name": img.name, "filepath": fp})

# 2. Bounds & geometry counts
min_v = Vector((1e9, 1e9, 1e9))
max_v = Vector((-1e9, -1e9, -1e9))
total_verts = 0
total_polys = 0
for o in meshes:
    total_verts += len(o.data.vertices)
    total_polys += len(o.data.polygons)
    mw = o.matrix_world
    for v in o.data.vertices:
        p = mw @ v.co
        min_v.x = min(min_v.x, p.x); min_v.y = min(min_v.y, p.y); min_v.z = min(min_v.z, p.z)
        max_v.x = max(max_v.x, p.x); max_v.y = max(max_v.y, p.y); max_v.z = max(max_v.z, p.z)

# 3. Materials check
flat_2node = []
bump_mats = 0
brick_obj_coord = []
wave_wood_mats = []
for mat in bpy.data.materials:
    nt = mat.node_tree
    if not nt:
        flat_2node.append(mat.name)
        continue
    nodes = list(nt.nodes)
    if len(nodes) <= 2:
        flat_2node.append(mat.name)
    if any(n.type in ("BUMP", "NORMAL_MAP", "DISPLACEMENT") for n in nodes):
        bump_mats += 1
    for n in nodes:
        if n.type == "TEX_BRICK":
            vec_in = n.inputs.get("Vector")
            if vec_in and vec_in.is_linked:
                src = vec_in.links[0].from_socket
                src_node = vec_in.links[0].from_node
                # Walk back through Mapping node
                if src_node.type == "MAPPING" and src_node.inputs["Vector"].is_linked:
                    src = src_node.inputs["Vector"].links[0].from_socket
                    src_node = src_node.inputs["Vector"].links[0].from_node
                if src_node.type == "TEX_COORD" and src.name == "Object":
                    brick_obj_coord.append(mat.name)
            else:
                brick_obj_coord.append(mat.name + " (unlinked)")
        if n.type == "TEX_WAVE" and any(k in mat.name.lower() for k in ("wood", "oak", "walnut", "timber", "floor")):
            wave_wood_mats.append(mat.name)

# 4. Build per-object world triangles, BVH trees, closed-shell & island decomposition
def tri_2d_overlap_area(t1, t2, normal):
    # Project onto dominant plane perpendicular to normal
    ax = abs(normal.x); ay = abs(normal.y); az = abs(normal.z)
    if az >= ax and az >= ay:
        proj = lambda p: (p.x, p.y)
    elif ax >= ay:
        proj = lambda p: (p.y, p.z)
    else:
        proj = lambda p: (p.x, p.z)
    poly1 = [proj(p) for p in t1]
    poly2 = [proj(p) for p in t2]
    # Ensure CCW
    def signed_area(poly):
        a = 0.0
        for i in range(len(poly)):
            x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % len(poly)]
            a += x1 * y2 - x2 * y1
        return 0.5 * a
    if signed_area(poly1) < 0:
        poly1.reverse()
    if signed_area(poly2) < 0:
        poly2.reverse()
    # Sutherland-Hodgman clip poly1 by poly2
    output = poly1
    for i in range(len(poly2)):
        if not output:
            return 0.0
        ax_, ay_ = poly2[i]
        bx_, by_ = poly2[(i + 1) % len(poly2)]
        ex, ey = bx_ - ax_, by_ - ay_
        inp = output
        output = []
        s = inp[-1]
        s_in = (ex * (s[1] - ay_) - ey * (s[0] - ax_)) >= -1e-9
        for e in inp:
            e_in = (ex * (e[1] - ay_) - ey * (e[0] - ax_)) >= -1e-9
            if e_in:
                if not s_in:
                    # intersect
                    dx, dy = e[0] - s[0], e[1] - s[1]
                    denom = ex * dy - ey * dx
                    if abs(denom) > 1e-12:
                        t = (ex * (ay_ - s[1]) - ey * (ax_ - s[0])) / denom
                        output.append((s[0] + t * dx, s[1] + t * dy))
                output.append(e)
            elif s_in:
                dx, dy = e[0] - s[0], e[1] - s[1]
                denom = ex * dy - ey * dx
                if abs(denom) > 1e-12:
                    t = (ex * (ay_ - s[1]) - ey * (ax_ - s[0])) / denom
                    output.append((s[0] + t * dx, s[1] + t * dy))
            s, s_in = e, e_in
    if len(output) < 3:
        return 0.0
    # Scale projected area back to 3D area
    dom = max(ax, ay, az)
    return abs(signed_area(output)) / max(dom, 1e-9)

all_tris = []  # (obj_idx, mat_name, n, d, (v0,v1,v2), (minx,maxx,miny,maxy,minz,maxz))
obj_bms = []
closed_total = 0
inverted_count = 0
inverted_samples = []
islands = []  # dict with obj_name, verts_world, tris_idx, bvh, bbox, z_min, z_max, center

for oi, o in enumerate(meshes):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    mats = [s.material.name if s.material else "NONE" for s in o.material_slots]

    # Collect triangles for SAT
    tri_loops = bm.calc_loop_triangles()
    for lt in tri_loops:
        f = lt[0].face
        v0, v1, v2 = lt[0].vert.co.copy(), lt[1].vert.co.copy(), lt[2].vert.co.copy()
        cr = (v1 - v0).cross(v2 - v0)
        area = 0.5 * cr.length
        if area < 1e-7:
            continue
        n = cr.normalized()
        d = n.dot(v0)
        mn_x = min(v0.x, v1.x, v2.x); mx_x = max(v0.x, v1.x, v2.x)
        mn_y = min(v0.y, v1.y, v2.y); mx_y = max(v0.y, v1.y, v2.y)
        mn_z = min(v0.z, v1.z, v2.z); mx_z = max(v0.z, v1.z, v2.z)
        mname = mats[f.material_index] if f.material_index < len(mats) else "NONE"
        all_tris.append((oi, o.name, mname, n, d, (v0, v1, v2), (mn_x, mx_x, mn_y, mx_y, mn_z, mx_z)))

    # Connected components (islands) via vertex adjacency
    visited = set()
    for v in bm.verts:
        if v.index in visited:
            continue
        comp_v = []
        comp_f = set()
        q = deque([v])
        visited.add(v.index)
        while q:
            cur = q.popleft()
            comp_v.append(cur)
            for e in cur.link_edges:
                nb = e.other_vert(cur)
                if nb.index not in visited:
                    visited.add(nb.index)
                    q.append(nb)
                for f in e.link_faces:
                    comp_f.add(f)
        if not comp_f:
            continue
        # Check closed shell
        is_closed = True
        for f in comp_f:
            for e in f.edges:
                if len(e.link_faces) != 2:
                    is_closed = False
                    break
            if not is_closed:
                break
        if is_closed:
            closed_total += 1
            vol = 0.0
            for f in comp_f:
                fvs = [fv.co for fv in f.verts]
                for k in range(1, len(fvs) - 1):
                    vol += fvs[0].dot(fvs[k].cross(fvs[k + 1])) / 6.0
            if vol < -1e-7:
                inverted_count += 1
                if len(inverted_samples) < 10:
                    c_pt = sum((cv.co for cv in comp_v), Vector()) / len(comp_v)
                    inverted_samples.append({"obj": o.name, "vol": round(vol, 6), "center": [round(c_pt.x, 3), round(c_pt.y, 3), round(c_pt.z, 3)]})

        # Build mini-BVH for island
        vmap = {cv.index: idx for idx, cv in enumerate(comp_v)}
        pts = [cv.co.copy() for cv in comp_v]
        polys_idx = []
        for f in comp_f:
            fvs = [vmap[fv.index] for fv in f.verts]
            for k in range(1, len(fvs) - 1):
                polys_idx.append((fvs[0], fvs[k], fvs[k + 1]))
        mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        bvh = BVHTree.FromPolygons(pts, polys_idx)
        islands.append({
            "obj": o.name,
            "pts": pts,
            "bvh": bvh,
            "mn": mn,
            "mx": mx,
            "z_min": mn.z,
            "z_max": mx.z,
            "center": (mn + mx) * 0.5,
        })
    bm.free()

# 5. Strict 3-category plane-bucketed SAT at 4mm and 6mm (>= 0.1 cm^2 = 1e-5 m^2)
def run_sat(tol_mm):
    tol = tol_mm / 1000.0
    buckets = defaultdict(list)
    for idx, t in enumerate(all_tris):
        n = t[3]
        # Canonicalize normal sign for bucketing
        if n.x < -1e-4 or (abs(n.x) <= 1e-4 and n.y < -1e-4) or (abs(n.x) <= 1e-4 and abs(n.y) <= 1e-4 and n.z < 0):
            cn = -n; cd = -t[4]
        else:
            cn = n; cd = t[4]
        key = (round(cn.x * 20), round(cn.y * 20), round(cn.z * 20))
        d_bin = int(math.floor(cd / (tol * 2.0)))
        buckets[(key, d_bin)].append(idx)
        buckets[(key, d_bin + 1)].append(idx)

    seen_pairs = set()
    diff_mat = 0
    cross_obj = 0
    same_obj = 0
    opp_total = 0
    samples = []

    for bkey, idxs in buckets.items():
        if len(idxs) < 2:
            continue
        # Sort by min_x for sweep
        idxs_sorted = sorted(idxs, key=lambda i: all_tris[i][6][0])
        n_b = len(idxs_sorted)
        for a in range(n_b):
            i = idxs_sorted[a]
            ti = all_tris[i]
            bi = ti[6]
            for b in range(a + 1, n_b):
                j = idxs_sorted[b]
                tj = all_tris[j]
                bj = tj[6]
                if bj[0] > bi[1] + tol:
                    break
                if bj[2] > bi[3] + tol or bi[2] > bj[3] + tol:
                    continue
                if bj[4] > bi[5] + tol or bi[4] > bj[5] + tol:
                    continue
                pair = (i, j) if i < j else (j, i)
                if pair in seen_pairs:
                    continue
                seen_pairs.add(pair)
                dot = ti[3].dot(tj[3])
                if abs(dot) < 0.995:
                    continue
                if dot > 0:
                    dist = abs(ti[4] - tj[4])
                else:
                    dist = abs(ti[4] + tj[4])
                if dist > tol:
                    continue
                area = tri_2d_overlap_area(ti[5], tj[5], ti[3])
                if area < 1e-5:  # 0.1 cm^2
                    continue
                if dot < 0:
                    opp_total += 1
                    continue
                if ti[2] != tj[2]:
                    diff_mat += 1
                    cat = "diff_mat_same_normal"
                elif ti[0] != tj[0]:
                    cross_obj += 1
                    cat = "cross_obj_same_mat_same_normal"
                else:
                    same_obj += 1
                    cat = "same_obj_same_mat_same_normal"
                if len(samples) < 12:
                    samples.append({
                        "cat": cat,
                        "obj_a": ti[1], "mat_a": ti[2],
                        "obj_b": tj[1], "mat_b": tj[2],
                        "dist_mm": round(dist * 1000, 2),
                        "area_cm2": round(area * 10000, 2),
                    })
    return {
        "diff_mat_same_normal": diff_mat,
        "cross_obj_same_mat_same_normal": cross_obj,
        "same_obj_same_mat_same_normal": same_obj,
        "opp_normal_total": opp_total,
        "samples": samples,
    }

sat_4mm = run_sat(4.0)
sat_6mm = run_sat(6.0)

# 6. Symmetric surface-to-surface BFS floating audit (18mm and 25mm, both z<=0.12m and z<=0.025m)
def run_floating_bfs(tol_mm, ground_z):
    tol = tol_mm / 1000.0
    n_isl = len(islands)
    grounded = [False] * n_isl
    q = deque()
    for idx, isl in enumerate(islands):
        if isl["z_min"] <= ground_z:
            grounded[idx] = True
            q.append(idx)

    # Spatial grid for fast bbox overlap lookup (2m cells)
    cell_sz = 2.0
    grid = defaultdict(list)
    for idx, isl in enumerate(islands):
        x0 = int(math.floor((isl["mn"].x - tol) / cell_sz)); x1 = int(math.floor((isl["mx"].x + tol) / cell_sz))
        y0 = int(math.floor((isl["mn"].y - tol) / cell_sz)); y1 = int(math.floor((isl["mx"].y + tol) / cell_sz))
        z0 = int(math.floor((isl["mn"].z - tol) / cell_sz)); z1 = int(math.floor((isl["mx"].z + tol) / cell_sz))
        for cx in range(x0, x1 + 1):
            for cy in range(y0, y1 + 1):
                for cz in range(z0, z1 + 1):
                    grid[(cx, cy, cz)].append(idx)

    def connected(a_idx, b_idx):
        a = islands[a_idx]; b = islands[b_idx]
        if a["mx"].x + tol < b["mn"].x or b["mx"].x + tol < a["mn"].x: return False
        if a["mx"].y + tol < b["mn"].y or b["mx"].y + tol < a["mn"].y: return False
        if a["mx"].z + tol < b["mn"].z or b["mx"].z + tol < a["mn"].z: return False
        if a["bvh"].overlap(b["bvh"]):
            return True
        # Bidirectional vertex-to-BVH check
        for p in a["pts"]:
            _, _, _, d = b["bvh"].find_nearest(p, tol)
            if d is not None and d <= tol:
                return True
        for p in b["pts"]:
            _, _, _, d = a["bvh"].find_nearest(p, tol)
            if d is not None and d <= tol:
                return True
        return False

    while q:
        cur = q.popleft()
        isl = islands[cur]
        x0 = int(math.floor((isl["mn"].x - tol) / cell_sz)); x1 = int(math.floor((isl["mx"].x + tol) / cell_sz))
        y0 = int(math.floor((isl["mn"].y - tol) / cell_sz)); y1 = int(math.floor((isl["mx"].y + tol) / cell_sz))
        z0 = int(math.floor((isl["mn"].z - tol) / cell_sz)); z1 = int(math.floor((isl["mx"].z + tol) / cell_sz))
        cands = set()
        for cx in range(x0, x1 + 1):
            for cy in range(y0, y1 + 1):
                for cz in range(z0, z1 + 1):
                    for nb in grid[(cx, cy, cz)]:
                        if not grounded[nb]:
                            cands.add(nb)
        for nb in cands:
            if connected(cur, nb):
                grounded[nb] = True
                q.append(nb)

    floating = [idx for idx, g in enumerate(grounded) if not g]
    samples = []
    for idx in floating[:15]:
        isl = islands[idx]
        samples.append({
            "obj": isl["obj"],
            "z_min": round(isl["z_min"], 4),
            "center": [round(isl["center"].x, 3), round(isl["center"].y, 3), round(isl["center"].z, 3)],
            "size": [round(isl["mx"].x - isl["mn"].x, 3), round(isl["mx"].y - isl["mn"].y, 3), round(isl["mx"].z - isl["mn"].z, 3)],
        })
    return {
        "tol_mm": tol_mm,
        "ground_z": ground_z,
        "total_islands": n_isl,
        "grounded_count": n_isl - len(floating),
        "floating_count": len(floating),
        "samples": samples,
    }

fl_18_012 = run_floating_bfs(18.0, 0.12)
fl_18_0025 = run_floating_bfs(18.0, 0.025)
fl_25_012 = run_floating_bfs(25.0, 0.12)

# 7. Mirrored UV check on image-textured faces
img_mats = set()
for mat in bpy.data.materials:
    if mat.node_tree and any(n.type == "TEX_IMAGE" and n.image is not None for n in mat.node_tree.nodes):
        img_mats.add(mat.name)

mirrored_uv_faces = 0
total_img_faces = 0
for o in meshes:
    me = o.data
    if not me.uv_layers:
        continue
    uv_layer = me.uv_layers.active.data
    mats = [s.material.name if s.material else "NONE" for s in o.material_slots]
    for p in me.polygons:
        mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        if mname not in img_mats:
            continue
        total_img_faces += 1
        uvs = [uv_layer[li].uv for li in p.loop_indices]
        area2 = 0.0
        for k in range(len(uvs)):
            u1, v1 = uvs[k]; u2, v2 = uvs[(k + 1) % len(uvs)]
            area2 += u1 * v2 - u2 * v1
        if area2 < -1e-8:
            mirrored_uv_faces += 1

# 8. Build combined scene BVH (excluding glazing) for forensic vertical-circulation & doorway checks
non_glass_verts = []
non_glass_polys = []
non_glass_meta = []  # (obj_name, mat_name) per poly
for o in meshes:
    me = o.data
    mw = o.matrix_world
    mats = [s.material.name if s.material else "NONE" for s in o.material_slots]
    base_v = len(non_glass_verts)
    for v in me.vertices:
        non_glass_verts.append(mw @ v.co)
    for p in me.polygons:
        mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        if "glass" in mname.lower() or "glaz" in mname.lower() or "kalwall" in mname.lower():
            continue
        vs = [base_v + vi for vi in p.vertices]
        for k in range(1, len(vs) - 1):
            non_glass_polys.append((vs[0], vs[k], vs[k + 1]))
            non_glass_meta.append((o.name, mname))
scene_bvh = BVHTree.FromPolygons(non_glass_verts, non_glass_polys)

# 8a. Forensic Stair Tread Headroom Raycast Audit!
stair_headroom = {}
for o in meshes:
    if "stair" not in o.name.lower():
        continue
    mw = o.matrix_world
    me = o.data
    tread_faces = []
    for p in me.polygons:
        wn = (mw.to_3x3() @ p.normal).normalized()
        if wn.z > 0.95:
            wc = mw @ p.center
            # Stair tread footprint check (area between 0.15 and 2.5 m^2)
            if 0.15 <= p.area <= 2.5 and 0.25 < wc.z < 14.5:
                tread_faces.append((wc, p.area))
    blocked_treads = []
    for wc, area in tread_faces:
        hit_loc, hit_norm, hit_idx, hit_dist = scene_bvh.ray_cast(wc + Vector((0, 0, 0.05)), Vector((0, 0, 1)), 2.00)
        if hit_loc is not None:
            h_obj, h_mat = non_glass_meta[hit_idx]
            if h_obj != o.name:  # ignore upper flight of same stair if open
                blocked_treads.append({
                    "tread_xyz": [round(wc.x, 3), round(wc.y, 3), round(wc.z, 3)],
                    "headroom_m": round(hit_dist + 0.05, 3),
                    "hit_obj": h_obj,
                    "hit_mat": h_mat,
                })
    stair_headroom[o.name] = {
        "total_treads_checked": len(tread_faces),
        "blocked_lt_205cm": len(blocked_treads),
        "samples": blocked_treads[:12],
    }

# 8b. Forensic Exhaust Stack vs Ceiling LED Troffer Collision Check in Engine Test Cells
# Find vertical exhaust cylinders & LED troffer boxes in Y > +28m, Z > 3.5m
exhaust_led_collisions = []
led_boxes = []
pipe_boxes = []
for isl in islands:
    if isl["center"].y > 28.0 and isl["z_max"] > 3.8 and isl["z_min"] < 4.5:
        sz = isl["mx"] - isl["mn"]
        if sz.z > 1.5 and sz.x < 0.6 and sz.y < 0.6:
            pipe_boxes.append(isl)
        elif sz.z < 0.3 and max(sz.x, sz.y) > 1.0 and isl["z_min"] > 3.8:
            led_boxes.append(isl)

for pb in pipe_boxes:
    for lb in led_boxes:
        if (pb["mn"].x <= lb["mx"].x and pb["mx"].x >= lb["mn"].x and
            pb["mn"].y <= lb["mx"].y and pb["mx"].y >= lb["mn"].y and
            pb["mn"].z <= lb["mx"].z and pb["mx"].z >= lb["mn"].z):
            exhaust_led_collisions.append({
                "pipe_obj": pb["obj"],
                "pipe_xy": [round(pb["center"].x, 3), round(pb["center"].y, 3)],
                "pipe_z": [round(pb["z_min"], 3), round(pb["z_max"], 3)],
                "led_obj": lb["obj"],
                "led_xy": [round(lb["center"].x, 3), round(lb["center"].y, 3)],
                "led_z": [round(lb["z_min"], 3), round(lb["z_max"], 3)],
            })

# 8c. List all semantic mesh names + bounding boxes
mesh_inventory = []
for o in sorted(meshes, key=lambda x: x.name):
    mw = o.matrix_world
    pts = [mw @ v.co for v in o.data.vertices]
    if not pts:
        continue
    mesh_inventory.append({
        "name": o.name,
        "verts": len(o.data.vertices),
        "polys": len(o.data.polygons),
        "x": [round(min(p.x for p in pts), 2), round(max(p.x for p in pts), 2)],
        "y": [round(min(p.y for p in pts), 2), round(max(p.y for p in pts), 2)],
        "z": [round(min(p.z for p in pts), 2), round(max(p.z for p in pts), 2)],
    })

report = {
    "building_id": BUILDING_ID,
    "asset_path": str(ASSET_PATH),
    "asset_sha256": sha256,
    "file_size_bytes": file_size,
    "blender_version": bpy.app.version_string,
    "contract": {
        "scene_name": scene.name,
        "sole_collection_ok": sole_collection_ok,
        "subcollections": [c.name for c in target_coll.children] if target_coll else [],
        "root_ok": root_obj is not None and root_obj.type == "EMPTY" and tuple(round(v, 5) for v in root_obj.location) == (0.0, 0.0, 0.0),
        "object_count": len(all_objs),
        "mesh_count": len(meshes),
        "light_count": len(lights),
        "total_verts": total_verts,
        "total_polys": total_polys,
        "stray_objects": stray_objs,
        "unparented_objects": unparented,
        "camera_objects": cameras,
        "font_objects": fonts,
        "curve_objects": curves,
        "font_datablocks": font_dbs,
        "external_libraries": ext_libs,
        "massing_datablocks": massing_dbs,
        "visible_camera_lights": visible_lights,
        "packed_images": packed_imgs,
        "unpacked_images": unpacked_imgs,
        "bad_packed_image_paths": bad_img_paths,
    },
    "bounds_local_m": {
        "x": [round(min_v.x, 4), round(max_v.x, 4)],
        "y": [round(min_v.y, 4), round(max_v.y, 4)],
        "z": [round(min_v.z, 4), round(max_v.z, 4)],
        "size": [round(max_v.x - min_v.x, 4), round(max_v.y - min_v.y, 4), round(max_v.z - min_v.z, 4)],
    },
    "materials": {
        "total_materials": len(bpy.data.materials),
        "flat_2node_count": len(flat_2node),
        "flat_2node_names": flat_2node,
        "bump_material_count": bump_mats,
        "brick_tex_object_coord_materials": brick_obj_coord,
        "wave_wood_materials": wave_wood_mats,
    },
    "sat_coplanar_audit": {
        "triangles_evaluated": len(all_tris),
        "4mm": sat_4mm,
        "6mm": sat_6mm,
    },
    "closed_shells_audit": {
        "total_closed_shells": closed_total,
        "inverted_count": inverted_count,
        "samples": inverted_samples,
    },
    "floating_audit": {
        "18mm_ground_12cm": fl_18_012,
        "18mm_ground_25mm": fl_18_0025,
        "25mm_ground_12cm": fl_25_012,
    },
    "uv_mirror_audit": {
        "image_materials": sorted(img_mats),
        "total_image_textured_faces": total_img_faces,
        "mirrored_uv_face_count": mirrored_uv_faces,
    },
    "forensic_stair_headroom": stair_headroom,
    "forensic_exhaust_led_collisions": exhaust_led_collisions,
    "mesh_inventory": mesh_inventory,
}

report_path = OUT_DIR / "inspection_report.json"
report_path.write_text(json.dumps(report, indent=2) + "\n")
print(f"[R138 R01 AUDIT DONE in {time.time()-t0:.1f}s] Report -> {report_path}")
print(json.dumps({
    "sha256": sha256,
    "sat_4mm": {k: sat_4mm[k] for k in ["diff_mat_same_normal", "cross_obj_same_mat_same_normal", "same_obj_same_mat_same_normal"]},
    "sat_6mm": {k: sat_6mm[k] for k in ["diff_mat_same_normal", "cross_obj_same_mat_same_normal", "same_obj_same_mat_same_normal"]},
    "inverted": inverted_count,
    "floating_18_12cm": fl_18_012["floating_count"],
    "floating_18_25mm": fl_18_0025["floating_count"],
    "mirrored_uvs": mirrored_uv_faces,
    "stair_headroom": {k: v["blocked_lt_205cm"] for k, v in stair_headroom.items()},
    "exhaust_led_collisions": len(exhaust_led_collisions),
}, indent=2))

# 9. Render 6 Independent Cycles Metal GPU Verification Probes!
scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "METAL"
prefs.get_devices()
gpu_ok = False
for d in prefs.devices:
    if d.type == "METAL":
        d.use = True
        gpu_ok = True
scene.cycles.device = "GPU" if gpu_ok else "CPU"
scene.cycles.use_denoising = True
scene.cycles.samples = 48
scene.render.resolution_x = 1280
scene.render.resolution_y = 800
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"

# Set up clean sky world for independent verification (Blender 5.3 MULTIPLE_SCATTERING)
w = bpy.data.worlds.new("VerifierWorld")
scene.world = w
nt = w.node_tree
nt.nodes.clear()
bg = nt.nodes.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 0.85
sky = nt.nodes.new("ShaderNodeTexSky")
sky.sky_type = "MULTIPLE_SCATTERING"
sky.sun_elevation = math.radians(38)
sky.sun_rotation = math.radians(215)
out = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

# Add neutral ground plane outside Asset collection for exterior context
bpy.ops.mesh.primitive_plane_add(size=240, location=(0, 0, -0.02))
gp = bpy.context.active_object
gp.name = "_VerifierGround"
gmat = bpy.data.materials.new("_VerifierGroundMat")
gmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.28, 0.31, 0.25, 1.0)
gmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
gp.data.materials.append(gmat)

cam_data = bpy.data.cameras.new("_VerifierCam")
cam_obj = bpy.data.objects.new("_VerifierCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

def render_probe(fname, loc, target, lens=32.0, sun_rot_deg=215.0, samples=48):
    sky.sun_rotation = math.radians(sun_rot_deg)
    scene.cycles.samples = samples
    cam_data.lens = lens
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(RENDERS_DIR / fname)
    bpy.ops.render.render(write_still=True)
    print(f"Rendered {fname} (GPU={gpu_ok})")

probes = [
    # 1. NW Loading Portal close-up (verify N-S door order vs S08B)
    ("r01_probe_ext_01_nw_loading_portal.png", (-28.5, 29.5, 3.2), (-15.5, 27.5, 2.5), 35.0, 125.0, 48),
    # 2. 3F Double-Skin / Bay 4 Solar Trellis junction & 2F terrace guardrail close-up
    ("r01_probe_ext_02_3f_trellis_junction.png", (12.0, -45.0, 13.5), (4.5, -31.0, 13.8), 42.0, 215.0, 48),
    # 3. South Main Entry HLAB1 close-up (verify waiting chairs right behind paired entry doors)
    ("r01_probe_ext_03_south_entry_threshold.png", (7.8, -39.5, 2.0), (8.2, -31.5, 1.5), 40.0, 215.0, 48),
    # 4. L1 Atrium Feature Stair looking UP at L2 ceiling cutout collision
    ("r01_probe_int_01_atrium_stair_collision.png", (10.5, -27.5, 1.8), (7.5, -20.0, 3.8), 24.0, 215.0, 64),
    # 5. North Engine Test Cell close-up (exhaust stack piercing ceiling LED + raw brick corners)
    ("r01_probe_int_02_engine_cell_pipe_led.png", (-13.5, 31.0, 2.1), (-11.2, 35.8, 2.8), 26.0, 215.0, 64),
    # 6. 2F PBE Semi-Anechoic Chamber (exposed exterior red brick inside acoustic room)
    ("r01_probe_int_03_pbe_anechoic_brick.png", (19.5, -36.5, 6.2), (14.5, -27.5, 6.4), 24.0, 215.0, 64),
]

for fname, loc, tgt, lens, srot, smp in probes:
    render_probe(fname, loc, tgt, lens=lens, sun_rot_deg=srot, samples=smp)
