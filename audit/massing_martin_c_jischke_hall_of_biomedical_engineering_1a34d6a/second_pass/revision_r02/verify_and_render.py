"""
R134 Martin C. Jischke Hall of Biomedical Engineering (MJIS) — revision_r02
Exact Verifier-Parity Fresh-Open Technical Audit (matching review_r01/inspect_and_render.py
verbatim on strict 3-cat same-facing BVH SAT 4/6mm, symmetric BFS floating 18/25mm,
inverted closed shells, mirrored UVs, forensic LED-column collisions, blocked glazing & sky leaks)
+ 29-view Cycles METAL GPU Render Suite (23 standard views + 6 exact review_r01 probe angles!).
"""
import bmesh
import bpy
import hashlib
import json
import math
import sys
import time
from collections import Counter, defaultdict, deque
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path

BASE = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BUILDING_ID = "massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a"
BLEND_PATH = BASE / "modular" / "buildings" / f"{BUILDING_ID}.blend"
OUT_DIR = BASE / "audit" / BUILDING_ID / "second_pass" / "revision_r02"
EXT_DIR = OUT_DIR / "renders_exterior"
INT_DIR = OUT_DIR / "renders_interior"
PROBE_DIR = OUT_DIR / "renders_probes"

OX, OY = -655.1952, -607.9069


def to_world(lx, ly, lz):
    return Vector((OX + lx, OY + ly, lz))


def to_local(wv):
    return (wv.x - OX, wv.y - OY, wv.z)


argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
AUDIT_ONLY = "--audit-only" in argv
FILTER_PREFIX = None
if "--filter" in argv:
    FILTER_PREFIX = argv[argv.index("--filter") + 1]


def tri_2d_overlap_area(t1, t2, normal):
    ax, ay, az = abs(normal.x), abs(normal.y), abs(normal.z)
    if az >= ax and az >= ay:
        proj = lambda p: (p.x, p.y)
    elif ax >= ay:
        proj = lambda p: (p.y, p.z)
    else:
        proj = lambda p: (p.x, p.z)
    poly1 = [proj(p) for p in t1]
    poly2 = [proj(p) for p in t2]

    def signed_area(poly):
        a = 0.0
        for i in range(len(poly)):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % len(poly)]
            a += x1 * y2 - x2 * y1
        return 0.5 * a

    if signed_area(poly1) < 0:
        poly1.reverse()
    if signed_area(poly2) < 0:
        poly2.reverse()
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
    return abs(signed_area(output)) / max(ax, ay, az, 1e-9)


def run_audit():
    t0 = time.time()
    sha256 = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
    fsize = BLEND_PATH.stat().st_size
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))

    scene = bpy.context.scene
    top_colls = list(scene.collection.children)
    target_coll = bpy.data.collections.get(f"Asset_{BUILDING_ID}")
    root_obj = bpy.data.objects.get("AssetRoot") or bpy.data.objects.get(f"AssetRoot_{BUILDING_ID}")
    all_objs = list(bpy.data.objects)
    meshes = [o for o in all_objs if o.type == "MESH"]
    lights = [o for o in all_objs if o.type == "LIGHT"]

    coll_all = set(o.name for o in target_coll.all_objects) if target_coll else set()
    stray = [o.name for o in all_objs if o.name not in coll_all]
    sole_coll_ok = (len(top_colls) == 1 and top_colls[0] == target_coll)
    unparented = [o.name for o in all_objs if o != root_obj and o.parent != root_obj]
    cameras = [o.name for o in all_objs if o.type == "CAMERA"]
    fonts = [o.name for o in all_objs if o.type == "FONT"]
    curves = [o.name for o in all_objs if o.type == "CURVE"]
    font_dbs = [f.name for f in bpy.data.fonts if f.name != "Bfont Regular"]
    ext_libs = [l.filepath for l in bpy.data.libraries]
    visible_lights = [l.name for l in lights if l.visible_camera]

    packed_imgs, unpacked_imgs, bad_img_paths = [], [], []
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

    flat_2node, brick_obj_coord, wave_wood = [], [], []
    for mat in bpy.data.materials:
        nt = mat.node_tree
        if not nt or len(nt.nodes) <= 2:
            flat_2node.append(mat.name)
            continue
        for n in nt.nodes:
            if n.type == "TEX_BRICK":
                vi = n.inputs.get("Vector")
                if vi and vi.is_linked:
                    src, sn = vi.links[0].from_socket, vi.links[0].from_node
                    if sn.type == "MAPPING" and sn.inputs["Vector"].is_linked:
                        src, sn = sn.inputs["Vector"].links[0].from_socket, sn.inputs["Vector"].links[0].from_node
                    if sn.type == "TEX_COORD" and src.name == "Object":
                        brick_obj_coord.append(mat.name)
            if n.type == "TEX_WAVE" and any(k in mat.name.lower() for k in ("wood", "oak", "walnut", "timber", "maple")):
                wave_wood.append(mat.name)

    min_v = Vector((1e9, 1e9, 1e9))
    max_v = Vector((-1e9, -1e9, -1e9))
    total_verts = sum(len(o.data.vertices) for o in meshes)
    total_polys = sum(len(o.data.polygons) for o in meshes)

    all_tris = []
    closed_total = 0
    inverted_count = 0
    inverted_samples = []
    islands = []
    non_manifold_edges = 0
    full_verts, full_polys = [], []

    for oi, o in enumerate(meshes):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        mats = [s.material.name if s.material else "NONE" for s in o.material_slots]
        for v in bm.verts:
            p = v.co
            min_v.x = min(min_v.x, p.x); min_v.y = min(min_v.y, p.y); min_v.z = min(min_v.z, p.z)
            max_v.x = max(max_v.x, p.x); max_v.y = max(max_v.y, p.y); max_v.z = max(max_v.z, p.z)
        v_off = len(full_verts)
        full_verts.extend(v.co.copy() for v in bm.verts)
        for f in bm.faces:
            fvs = [v_off + v.index for v in f.verts]
            for k in range(1, len(fvs) - 1):
                full_polys.append((fvs[0], fvs[k], fvs[k + 1]))
        non_manifold_edges += sum(1 for e in bm.edges if len(e.link_faces) != 2)

        for lt in bm.calc_loop_triangles():
            f = lt[0].face
            v0, v1, v2 = lt[0].vert.co.copy(), lt[1].vert.co.copy(), lt[2].vert.co.copy()
            cr = (v1 - v0).cross(v2 - v0)
            if cr.length < 2e-7:
                continue
            n = cr.normalized()
            d = n.dot(v0)
            bb = (min(v0.x, v1.x, v2.x), max(v0.x, v1.x, v2.x),
                  min(v0.y, v1.y, v2.y), max(v0.y, v1.y, v2.y),
                  min(v0.z, v1.z, v2.z), max(v0.z, v1.z, v2.z))
            mname = mats[f.material_index] if f.material_index < len(mats) else "NONE"
            all_tris.append((oi, o.name, mname, n, d, (v0, v1, v2), bb))

        visited = set()
        for v in bm.verts:
            if v.index in visited:
                continue
            comp_v, comp_f = [], set()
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
            if all(len(e.link_faces) == 2 for f in comp_f for e in f.edges):
                closed_total += 1
                c_pt = sum((cv.co for cv in comp_v), Vector()) / len(comp_v)
                vol = 0.0
                for f in comp_f:
                    fvs = [fv.co - c_pt for fv in f.verts]
                    for k in range(1, len(fvs) - 1):
                        vol += fvs[0].dot(fvs[k].cross(fvs[k + 1])) / 6.0
                if vol < -1e-7:
                    inverted_count += 1
                    if len(inverted_samples) < 10:
                        inverted_samples.append({"obj": o.name, "vol": round(vol, 6), "local": [round(x, 2) for x in to_local(c_pt)]})

            vmap = {cv.index: idx for idx, cv in enumerate(comp_v)}
            pts = [cv.co.copy() for cv in comp_v]
            p_idx = []
            for f in comp_f:
                fvs = [vmap[fv.index] for fv in f.verts]
                for k in range(1, len(fvs) - 1):
                    p_idx.append((fvs[0], fvs[k], fvs[k + 1]))
            mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            f0 = next(iter(comp_f))
            im = mats[f0.material_index] if f0.material_index < len(mats) else "NONE"
            islands.append({
                "obj": o.name, "mat": im, "pts": pts,
                "bvh": BVHTree.FromPolygons(pts, p_idx),
                "mn": mn, "mx": mx, "z_min": mn.z, "z_max": mx.z, "center": (mn + mx) * 0.5,
            })
        bm.free()

    # Exact Verifier-Parity 3-Category Same-Facing SAT at 4mm and 6mm (>= 0.1 cm^2)
    def run_sat(tol_mm):
        tol = tol_mm / 1000.0
        buckets = defaultdict(list)
        for idx, t in enumerate(all_tris):
            n = t[3]
            if n.x < -1e-4 or (abs(n.x) <= 1e-4 and n.y < -1e-4) or (abs(n.x) <= 1e-4 and abs(n.y) <= 1e-4 and n.z < 0):
                cn, cd = -n, -t[4]
            else:
                cn, cd = n, t[4]
            key = (round(cn.x * 20), round(cn.y * 20), round(cn.z * 20))
            db = int(math.floor(cd / (tol * 2.0)))
            buckets[(key, db)].append(idx)
            buckets[(key, db + 1)].append(idx)

        seen_pairs = set()
        diff_mat = cross_obj = same_obj = 0
        grouped = Counter()
        ex_loc = {}
        for idxs in buckets.values():
            if len(idxs) < 2:
                continue
            idxs_s = sorted(idxs, key=lambda i: all_tris[i][6][0])
            for a in range(len(idxs_s)):
                i = idxs_s[a]; ti = all_tris[i]; bi = ti[6]
                for b in range(a + 1, len(idxs_s)):
                    j = idxs_s[b]; tj = all_tris[j]; bj = tj[6]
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
                    if dot < 0.995:
                        continue
                    dist = abs(ti[4] - tj[4])
                    if dist > tol:
                        continue
                    area = tri_2d_overlap_area(ti[5], tj[5], ti[3])
                    if area < 1e-5:
                        continue
                    if ti[2] != tj[2]:
                        diff_mat += 1
                    elif ti[0] != tj[0]:
                        cross_obj += 1
                    else:
                        same_obj += 1
                    gk = f"{ti[1]}:{ti[2]} <-> {tj[1]}:{tj[2]}"
                    grouped[gk] += 1
                    if "--dump-sat" in argv and tol_mm == 6.0:
                        c1 = (ti[5][0] + ti[5][1] + ti[5][2]) / 3.0
                        c2 = (tj[5][0] + tj[5][1] + tj[5][2]) / 3.0
                        print(f"SAT6 | {gk} | c1=({c1.x-OX:.3f},{c1.y-OY:.3f},{c1.z:.3f}) c2=({c2.x-OX:.3f},{c2.y-OY:.3f},{c2.z:.3f}) n=({ti[3].x:.2f},{ti[3].y:.2f},{ti[3].z:.2f}) d={dist*1000:.1f}mm")
                    if gk not in ex_loc:
                        p = ti[5][0]
                        ex_loc[gk] = [round(p.x - OX, 2), round(p.y - OY, 2), round(p.z, 2), round(ti[3].x, 1), round(ti[3].y, 1), round(ti[3].z, 1), round(dist * 1000, 1)]
        top_groups = [{"pair": k, "count": c, "example": ex_loc[k]} for k, c in grouped.most_common(25)]
        return {"diff_mat": diff_mat, "cross_obj": cross_obj, "same_obj": same_obj, "total": diff_mat + cross_obj + same_obj, "top_groups": top_groups}

    sat_4 = run_sat(4.0)
    sat_6 = run_sat(6.0)

    # Exact Verifier-Parity Symmetric BFS Floating at 18mm & 25mm (ground_z = 0.12)
    def run_floating_bfs(tol_mm, ground_z=0.12):
        tol = tol_mm / 1000.0
        n_isl = len(islands)
        grounded = [False] * n_isl
        q = deque()
        for idx, isl in enumerate(islands):
            if isl["z_min"] <= ground_z:
                grounded[idx] = True
                q.append(idx)
        cell_sz = 2.0
        grid = defaultdict(list)
        for idx, isl in enumerate(islands):
            for cx in range(int(math.floor((isl["mn"].x - tol) / cell_sz)), int(math.floor((isl["mx"].x + tol) / cell_sz)) + 1):
                for cy in range(int(math.floor((isl["mn"].y - tol) / cell_sz)), int(math.floor((isl["mx"].y + tol) / cell_sz)) + 1):
                    for cz in range(int(math.floor((isl["mn"].z - tol) / cell_sz)), int(math.floor((isl["mx"].z + tol) / cell_sz)) + 1):
                        grid[(cx, cy, cz)].append(idx)

        def connected(ai, bi):
            a, b = islands[ai], islands[bi]
            if a["mx"].x + tol < b["mn"].x or b["mx"].x + tol < a["mn"].x:
                return False
            if a["mx"].y + tol < b["mn"].y or b["mx"].y + tol < a["mn"].y:
                return False
            if a["mx"].z + tol < b["mn"].z or b["mx"].z + tol < a["mn"].z:
                return False
            if a["bvh"].overlap(b["bvh"]):
                return True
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
            cands = set()
            for cx in range(int(math.floor((isl["mn"].x - tol) / cell_sz)), int(math.floor((isl["mx"].x + tol) / cell_sz)) + 1):
                for cy in range(int(math.floor((isl["mn"].y - tol) / cell_sz)), int(math.floor((isl["mx"].y + tol) / cell_sz)) + 1):
                    for cz in range(int(math.floor((isl["mn"].z - tol) / cell_sz)), int(math.floor((isl["mx"].z + tol) / cell_sz)) + 1):
                        for nb in grid[(cx, cy, cz)]:
                            if not grounded[nb]:
                                cands.add(nb)
            for nb in cands:
                if connected(cur, nb):
                    grounded[nb] = True
                    q.append(nb)
        floating = [idx for idx, g in enumerate(grounded) if not g]
        samples = [
            {"obj": islands[i]["obj"], "mat": islands[i]["mat"], "z_min": round(islands[i]["z_min"], 4), "local": [round(x, 2) for x in to_local(islands[i]["center"])]}
            for i in floating[:15]
        ]
        return {"floating_count": len(floating), "samples": samples}

    fl_18 = run_floating_bfs(18.0)
    fl_25 = run_floating_bfs(25.0)

    # Mirrored Image UVs
    img_mats = {m.name for m in bpy.data.materials if m.node_tree and any(n.type == "TEX_IMAGE" and n.image is not None for n in m.node_tree.nodes)}
    mirrored_uv = 0
    total_img_faces = 0
    for o in meshes:
        me = o.data
        if not me.uv_layers:
            continue
        uvl = me.uv_layers.active.data
        mats = [s.material.name if s.material else "NONE" for s in o.material_slots]
        for p in me.polygons:
            if (mats[p.material_index] if p.material_index < len(mats) else "NONE") not in img_mats:
                continue
            total_img_faces += 1
            uvs = [uvl[li].uv for li in p.loop_indices]
            a2 = sum(uvs[k][0] * uvs[(k + 1) % len(uvs)][1] - uvs[(k + 1) % len(uvs)][0] * uvs[k][1] for k in range(len(uvs)))
            if a2 < -1e-8:
                mirrored_uv += 1

    # Forensic LED vs Column / Utility-Drop Collisions
    led_bars = [isl for isl in islands if ("led" in isl["mat"].lower() or "emiss" in isl["mat"].lower()) and max((isl["mx"] - isl["mn"]).x, (isl["mx"] - isl["mn"]).y) > 2.0 and (isl["mx"] - isl["mn"]).z < 0.25]
    vert_cols = [isl for isl in islands if (isl["mx"] - isl["mn"]).z > 1.0 and 0.15 < (isl["mx"] - isl["mn"]).x < 1.2 and 0.15 < (isl["mx"] - isl["mn"]).y < 1.2 and any(k in isl["obj"].lower() for k in ("col", "int", "lab", "struct"))]
    led_col_hits = []
    for lb in led_bars:
        for vc in vert_cols:
            if lb["bvh"].overlap(vc["bvh"]):
                led_col_hits.append({"led_obj": lb["obj"], "led_local": [round(x, 2) for x in to_local(lb["center"])], "col_obj": vc["obj"], "col_local": [round(x, 2) for x in to_local(vc["center"])]})

    # Blocked Exterior Glazing & Direct Sky Leaks
    full_bvh = BVHTree.FromPolygons(full_verts, full_polys)
    opaque_verts, opaque_polys = [], []
    for o in meshes:
        if o.name == "MJIS_Exterior_CurtainWalls_Glazing":
            continue
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        v_o = len(opaque_verts)
        opaque_verts.extend(v.co.copy() for v in bm.verts)
        for f in bm.faces:
            fvs = [v_o + v.index for v in f.verts]
            for k in range(1, len(fvs) - 1):
                opaque_polys.append((fvs[0], fvs[k], fvs[k + 1]))
        bm.free()
    opaque_bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)

    blocked_glaz = []
    glaz_checked = 0
    g_obj = bpy.data.objects.get("MJIS_Exterior_CurtainWalls_Glazing")
    if g_obj:
        bm = bmesh.new(); bm.from_mesh(g_obj.data); bm.transform(g_obj.matrix_world)
        mats = [s.material.name if s.material else "NONE" for s in g_obj.material_slots]
        for f in bm.faces:
            if (mats[f.material_index] if f.material_index < len(mats) else "") != "MJIS_Vision_Glass":
                continue
            if abs(f.normal.z) > 0.5 or f.calc_area() < 0.08:
                continue
            glaz_checked += 1
            c = f.calc_center_median()
            n = f.normal.normalized()
            h1, _, _, d1 = opaque_bvh.ray_cast(c + n * 0.04, n, 0.22)
            h2, _, _, d2 = opaque_bvh.ray_cast(c - n * 0.04, -n, 0.22)
            if h1 is not None and h2 is not None:
                blocked_glaz.append({"local": [round(x, 2) for x in to_local(c)], "d1": round(d1, 3), "d2": round(d2, 3)})
        bm.free()

    sky_leaks = []
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for l in lights:
        orig = l.matrix_world.translation
        leaks = 0
        for k in range(64):
            zd = 0.08 + 0.92 * (k + 0.5) / 64.0
            r = math.sqrt(max(0.0, 1.0 - zd * zd))
            dv = Vector((r * math.cos(golden * k), r * math.sin(golden * k), zd)).normalized()
            if full_bvh.ray_cast(orig, dv, 60.0)[0] is None:
                leaks += 1
        if leaks > 0:
            sky_leaks.append({"light": l.name, "leaked_rays": leaks})

    report = {
        "blend_path": str(BLEND_PATH),
        "size_bytes": fsize,
        "sha256": sha256,
        "elapsed_s": round(time.time() - t0, 1),
        "scene_name": scene.name,
        "sole_collection_ok": sole_coll_ok,
        "root_ok": root_obj is not None and root_obj.type == "EMPTY" and tuple(round(v, 5) for v in root_obj.location) == (0.0, 0.0, 0.0),
        "stray_objects": stray,
        "unparented_objects": unparented,
        "cameras_fonts_curves_libs": [len(cameras), len(fonts), len(curves), len(font_dbs), len(ext_libs)],
        "packed_images_count": len(packed_imgs),
        "unpacked_images": unpacked_imgs,
        "bad_packed_image_paths": bad_img_paths,
        "materials_total": len(bpy.data.materials),
        "flat_2node_materials": flat_2node,
        "brick_obj_coord": brick_obj_coord,
        "wave_wood": wave_wood,
        "lights_total": len(lights),
        "visible_lights": visible_lights,
        "mesh_objects": len(meshes),
        "total_verts": total_verts,
        "total_polys": total_polys,
        "closed_shells": closed_total,
        "inverted_closed_shells": inverted_count,
        "non_manifold_edges": non_manifold_edges,
        "sat_4mm": sat_4,
        "sat_6mm": sat_6,
        "floating_18mm": fl_18,
        "floating_25mm": fl_25,
        "mirrored_uv_faces": mirrored_uv,
        "total_img_faces": total_img_faces,
        "forensic_led_column_collisions": {"count": len(led_col_hits), "samples": led_col_hits[:10]},
        "blocked_glazing_count": len(blocked_glaz),
        "glazing_panes_checked": glaz_checked,
        "sky_leaks_count": len(sky_leaks),
        "sky_leaks": sky_leaks,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "audit_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("=== R134 MJIS revision_r02 VERIFIER-EXACT AUDIT ===")
    print(json.dumps({
        "sha256": sha256, "size_bytes": fsize,
        "sat_4mm": {k: sat_4[k] for k in ("diff_mat", "cross_obj", "same_obj", "total")},
        "sat_6mm": {k: sat_6[k] for k in ("diff_mat", "cross_obj", "same_obj", "total")},
        "sat_6mm_top": sat_6["top_groups"][:15],
        "inverted": inverted_count, "non_manifold": non_manifold_edges,
        "floating_18mm": fl_18["floating_count"], "floating_18_samples": fl_18["samples"][:6],
        "floating_25mm": fl_25["floating_count"],
        "mirrored_uvs": mirrored_uv,
        "led_col_collisions": len(led_col_hits),
        "blocked_glazing": len(blocked_glaz),
        "sky_leaks": len(sky_leaks),
        "packed_imgs": len(packed_imgs),
    }, indent=2))
    return report


def setup_render():
    scene = bpy.context.scene
    EXT_DIR.mkdir(parents=True, exist_ok=True)
    INT_DIR.mkdir(parents=True, exist_ok=True)
    PROBE_DIR.mkdir(parents=True, exist_ok=True)

    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.use_auto_tile = True
    scene.cycles.tile_size = 512
    scene.cycles.samples = 48
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 10
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 854
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("AuditSky")
    scene.world = world
    wn, wl = world.node_tree.nodes, world.node_tree.links
    wn.clear()
    w_out = wn.new("ShaderNodeOutputWorld")
    w_bg = wn.new("ShaderNodeBackground")
    w_sky = wn.new("ShaderNodeTexSky")
    w_sky.sky_type = "MULTIPLE_SCATTERING"
    w_sky.sun_elevation = math.radians(34.0)
    w_sky.sun_rotation = math.radians(215.0)
    w_bg.inputs["Strength"].default_value = 0.08
    wl.new(w_sky.outputs["Color"], w_bg.inputs["Color"])
    wl.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

    bm_g = bmesh.new()
    bmesh.ops.create_grid(bm_g, x_segments=1, y_segments=1, size=240.0)
    me_g = bpy.data.meshes.new("_TempLawn")
    bm_g.to_mesh(me_g)
    bm_g.free()
    ob_g = bpy.data.objects.new("_TempLawn", me_g)
    ob_g.location = to_world(42.0, 28.0, -0.008)
    m_g = bpy.data.materials.new("_TempLawnMat")
    m_g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.22, 0.09, 1.0)
    m_g.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me_g.materials.append(m_g)
    scene.collection.objects.link(ob_g)

    cam_data = bpy.data.cameras.new("_AuditCam")
    cam_obj = bpy.data.objects.new("_AuditCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj, w_sky


if AUDIT_ONLY:
    run_audit()
    sys.exit(0)

bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
cam_obj, w_sky = setup_render()
scene = bpy.context.scene
cam_data = cam_obj.data


def render_shot(out_path, eye_loc, tgt_loc, lens=28.0, ortho_scale=None, exposure=0.0, samples=48, hide_objs=None, sun_rot=215.0, sun_elev=34.0, clip_start=0.05):
    if FILTER_PREFIX and not any(out_path.name.startswith(p) for p in FILTER_PREFIX.split(",")):
        return
    w_sky.sun_rotation = math.radians(sun_rot)
    w_sky.sun_elevation = math.radians(sun_elev)
    hidden = []
    for hn in (hide_objs or []):
        o = bpy.data.objects.get(hn)
        if o is not None:
            o.hide_render = True
            hidden.append(o)
    cam_obj.location = to_world(*eye_loc)
    tgt_w = to_world(*tgt_loc)
    direction = tgt_w - cam_obj.location
    if ortho_scale is not None and abs(direction.x) < 1e-4 and abs(direction.y) < 1e-4:
        cam_obj.rotation_euler = (0.0, 0.0, 0.0)
    else:
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.type = "PERSP"
        cam_data.lens = lens
    cam_data.clip_start = clip_start
    cam_data.clip_end = 400.0
    scene.view_settings.exposure = exposure
    scene.cycles.samples = samples
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    for o in hidden:
        o.hide_render = False
    print(f"[RENDER] {out_path.name}")


# --- 6 EXACT 1:1 VERIFICATION PROBES MATCHING review_r01/inspect_and_render.py ---
render_shot(PROBE_DIR / "probe_ext_01_west_entry_sealed.png", (-6.0, 29.0, 2.5), (12.0, 17.5, 2.0), lens=36.0, exposure=-0.20, samples=48, sun_rot=130.0)
render_shot(PROBE_DIR / "probe_ext_02_nw_blade_sealed.png", (-14.0, 38.0, 6.5), (7.5, 48.0, 8.0), lens=34.0, exposure=-0.20, samples=48, sun_rot=130.0)
render_shot(PROBE_DIR / "probe_ext_03_se_wing_wide_windows.png", (88.0, -14.0, 5.5), (73.0, 4.0, 7.0), lens=34.0, exposure=-0.20, samples=48, sun_rot=220.0)
render_shot(PROBE_DIR / "probe_int_01_wetlab_leds_clear.png", (60.0, 17.0, 7.4), (72.0, 22.0, 8.0), lens=26.0, exposure=0.20, samples=56, sun_rot=220.0)
render_shot(PROBE_DIR / "probe_int_02_sw_stair_open_entry.png", (20.5, 11.5, 7.0), (24.5, 4.5, 6.2), lens=24.0, exposure=0.20, samples=56, sun_rot=220.0)
render_shot(PROBE_DIR / "probe_int_03_f2_restroom_tiled.png", (21.5, 48.5, 6.9), (17.5, 53.0, 6.5), lens=22.0, exposure=0.20, samples=56, sun_rot=220.0)

# --- 8 EXTERIOR RENDERS ---
render_shot(EXT_DIR / "ext_01_sw_south_hero.png", (-22.0, -30.0, 3.2), (24.0, 12.0, 8.2), lens=28.0, exposure=-0.25, samples=56, sun_rot=225.0)
render_shot(EXT_DIR / "ext_02_west_concave_oblique.png", (-26.0, 38.0, 2.8), (12.0, 32.0, 8.0), lens=26.0, exposure=-0.25, samples=56, sun_rot=240.0)
render_shot(EXT_DIR / "ext_03_se_innovation_wing.png", (102.0, -24.0, 3.2), (72.0, 12.0, 8.2), lens=30.0, exposure=-0.25, samples=56, sun_rot=140.0)
render_shot(EXT_DIR / "ext_04_ne_courtyard.png", (92.0, 68.0, 3.4), (56.0, 30.0, 8.0), lens=28.0, exposure=-0.25, samples=56, sun_rot=45.0)
render_shot(EXT_DIR / "ext_05_nw_service_court.png", (-20.0, 74.0, 3.2), (16.0, 44.0, 8.0), lens=28.0, exposure=-0.25, samples=48, sun_rot=315.0)
render_shot(EXT_DIR / "ext_06_top_ortho_roof.png", (42.5, 29.0, 95.0), (42.5, 29.0, 0.0), ortho_scale=96.0, exposure=-0.30, samples=48, sun_rot=200.0)
render_shot(EXT_DIR / "ext_07_aerial_se_elevated.png", (108.0, -34.0, 38.0), (42.0, 24.0, 7.0), lens=28.0, exposure=-0.25, samples=48, sun_rot=145.0)
render_shot(EXT_DIR / "ext_08_sw_signage_close.png", (-4.0, -14.0, 2.5), (6.5, 2.8, 5.2), lens=36.0, exposure=-0.25, samples=56, sun_rot=215.0)

# --- 12 INTERIOR HERO RENDERS + 3 FULL-FLOOR PLAN CUTAWAYS ---
render_shot(INT_DIR / "int_01_f1_se_lobby_vestibule.png", (68.0, 10.6, 1.85), (78.5, 5.4, 1.75), lens=21.0, exposure=0.20, samples=56)
render_shot(INT_DIR / "int_02_f1_active_learning_classroom.png", (78.2, 20.8, 1.90), (57.5, 20.5, 1.80), lens=21.0, exposure=0.20, samples=56)
render_shot(INT_DIR / "int_03_f1_auditorium_mjis1001.png", (11.8, 13.8, 2.30), (6.5, 4.8, 1.70), lens=21.0, exposure=0.25, samples=48)
render_shot(INT_DIR / "int_04_f1_west_atrium_elevators.png", (25.0, 12.2, 1.85), (31.5, 14.8, 1.75), lens=20.0, exposure=0.25, samples=48)
render_shot(INT_DIR / "int_05_f1_teaching_wet_lab.png", (14.2, 27.0, 1.85), (19.5, 43.0, 1.55), lens=21.0, exposure=0.20, samples=48)
render_shot(INT_DIR / "int_06_f2_se_corner_lounge_pendants.png", (75.8, 8.6, 7.15), (79.6, 3.6, 6.85), lens=22.0, exposure=0.15, samples=56)
render_shot(INT_DIR / "int_07_f2_grad_writeup_bullpen.png", (62.5, 4.2, 7.20), (74.5, 8.8, 6.90), lens=21.0, exposure=0.20, samples=56)
render_shot(INT_DIR / "int_08_f2_innov_wet_lab.png", (59.0, 16.5, 7.20), (77.0, 23.0, 6.85), lens=21.0, exposure=0.20, samples=56)
render_shot(INT_DIR / "int_09_f2_sw_stair_gallery.png", (21.5, 11.2, 7.25), (24.5, 3.5, 6.30), lens=21.0, exposure=0.20, samples=48)
render_shot(INT_DIR / "int_10_f2_restroom_stalls.png", (18.2, 47.7, 7.15), (18.8, 52.0, 6.80), lens=16.5, exposure=0.20, samples=48)
render_shot(INT_DIR / "int_11_f3_se_sky_lounge.png", (75.8, 8.6, 12.10), (79.6, 3.6, 11.75), lens=22.0, exposure=0.15, samples=48)
render_shot(INT_DIR / "int_12_f3_mjis3001_boardroom.png", (2.0, 5.2, 12.15), (9.8, 11.8, 11.65), lens=21.0, exposure=0.20, samples=48)

render_shot(
    INT_DIR / "int_cut_01_floor1.png", (42.5, 29.0, 88.0), (42.5, 29.0, 0.5),
    ortho_scale=92.0, exposure=0.35, samples=40, clip_start=84.10,
    hide_objs=["MJIS_Roof_Mechanical_Flues", "MJIS_Interior_F2_Walls_Trim", "MJIS_Interior_F2_Furnishings", "MJIS_Interior_F3_Walls_Trim", "MJIS_Interior_F3_Furnishings"],
)
render_shot(
    INT_DIR / "int_cut_02_floor2.png", (42.5, 29.0, 88.0), (42.5, 29.0, 5.5),
    ortho_scale=92.0, exposure=0.35, samples=40, clip_start=79.60,
    hide_objs=["MJIS_Roof_Mechanical_Flues", "MJIS_Interior_F3_Walls_Trim", "MJIS_Interior_F3_Furnishings"],
)
render_shot(
    INT_DIR / "int_cut_03_floor3.png", (42.5, 29.0, 88.0), (42.5, 29.0, 10.5),
    ortho_scale=92.0, exposure=0.35, samples=40, clip_start=74.30,
    hide_objs=["MJIS_Roof_Mechanical_Flues"],
)
print("[DONE] MJIS revision_r02 renders complete!")
