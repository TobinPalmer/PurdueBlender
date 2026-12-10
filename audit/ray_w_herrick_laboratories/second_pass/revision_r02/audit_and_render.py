"""
Strict Verifier-3-Parity Technical Audit & Cycles Metal GPU Render Suite for R138 Ray W. Herrick Laboratories (revision_r02).
Implements the EXACT 3-category coplanar SAT (4mm & 6mm, >= 0.1 cm^2) AND symmetric surface-to-surface BVH BFS floating (18mm & 25mm)
used by verifier-3, plus Engine Cell exhaust-vs-LED collision checks.

Run audit only:
  /opt/homebrew/bin/blender -b modular/buildings/ray_w_herrick_laboratories.blend --python audit/ray_w_herrick_laboratories/second_pass/revision_r02/audit_and_render.py -- --no-render

Run full audit + Cycles Metal GPU render suite:
  /opt/homebrew/bin/blender -b modular/buildings/ray_w_herrick_laboratories.blend --python audit/ray_w_herrick_laboratories/second_pass/revision_r02/audit_and_render.py
"""

import hashlib
import json
import math
import os
import sys
from collections import defaultdict, deque
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "ray_w_herrick_laboratories"
COL_NAME = f"Asset_{ASSET_ID}"
BLEND_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/ray_w_herrick_laboratories.blend"
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/ray_w_herrick_laboratories/second_pass/revision_r02"
os.makedirs(OUT_DIR, exist_ok=True)

NO_RENDER = "--no-render" in sys.argv
SHOT_FILTER = None
for i, arg in enumerate(sys.argv):
    if arg == "--shots" and i + 1 < len(sys.argv):
        SHOT_FILTER = set(sys.argv[i + 1].split(","))


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _tri_2d_overlap_area(t1, t2, normal):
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
            x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % len(poly)]
            a += x1 * y2 - x2 * y1
        return 0.5 * a
    if signed_area(poly1) < 0: poly1.reverse()
    if signed_area(poly2) < 0: poly2.reverse()
    output = poly1
    for i in range(len(poly2)):
        if not output: return 0.0
        ax_, ay_ = poly2[i]; bx_, by_ = poly2[(i + 1) % len(poly2)]
        ex, ey = bx_ - ax_, by_ - ay_
        inp = output; output = []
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
    if len(output) < 3: return 0.0
    return abs(signed_area(output)) / max(max(ax, ay, az), 1e-9)


def run_strict_audit():
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    light_objs = [o for o in bpy.data.objects if o.type == "LIGHT"]

    asset_col = bpy.data.collections.get(COL_NAME)
    col_objs = set(o.name for o in asset_col.all_objects) if asset_col else set()
    stray_objs = [o.name for o in bpy.data.objects if o.name not in col_objs]

    xs, ys, zs = [], [], []
    for o in mesh_objs:
        mw = o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            xs.append(p.x); ys.append(p.y); zs.append(p.z)
    bounds = {
        "x": [round(min(xs), 4), round(max(xs), 4)],
        "y": [round(min(ys), 4), round(max(ys), 4)],
        "z": [round(min(zs), 4), round(max(zs), 4)],
    }
    bounds_ok = (bounds["x"][0] >= -23.16 and bounds["x"][1] <= 23.16 and
                 bounds["y"][0] >= -39.03 and bounds["y"][1] <= 39.03 and
                 bounds["z"][0] >= -0.001)

    massing_dbs = []
    for attr in ("objects", "meshes", "materials", "collections", "images", "scenes", "lights"):
        for db in getattr(bpy.data, attr):
            if "massing" in db.name.lower():
                massing_dbs.append(f"{attr}:{db.name}")
    font_dbs = [c.name for c in bpy.data.curves if isinstance(c, bpy.types.TextCurve)] + [o.name for o in bpy.data.objects if o.type == "FONT"]
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.name != "Render Result"]
    bad_img_paths = [
        im.name for im in bpy.data.images
        if im.name != "Render Result" and any(
            not (p == "" or p.startswith("//textures/")) or "/Users/" in p or "/tmp/" in p
            for p in [im.filepath or "", *[pf.filepath or "" for pf in im.packed_files]]
        )
    ]

    flat_2node_mats = []
    bad_obj_brick_mats = []
    for m in bpy.data.materials:
        nt = m.node_tree
        if nt is None or len(nt.nodes) <= 2:
            flat_2node_mats.append(m.name)
            continue
        for n in nt.nodes:
            if n.type == "TEX_BRICK":
                vin = n.inputs.get("Vector")
                uses_obj = True
                if vin and vin.is_linked:
                    fn = vin.links[0].from_node; fs = vin.links[0].from_socket
                    if fn.type == "MAPPING" and fn.inputs["Vector"].is_linked:
                        fs = fn.inputs["Vector"].links[0].from_socket
                        fn = fn.inputs["Vector"].links[0].from_node
                    uses_obj = (fn.type == "TEX_COORD" and fs.name == "Object")
                if uses_obj:
                    bad_obj_brick_mats.append(m.name)

    visible_lights = [o.name for o in light_objs if (o.visible_camera or o.visible_glossy or o.visible_transmission)]

    all_tris = []
    islands = []
    inverted_shells = []
    mirrored_uv_faces = 0
    total_uv_faces = 0

    for oi, o in enumerate(mesh_objs):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        mats = [s.material.name if s.material else "NONE" for s in o.material_slots]
        uvl = bm.loops.layers.uv.active
        if uvl:
            for f in bm.faces:
                total_uv_faces += 1
                uvs = [lp[uvl].uv for lp in f.loops]
                a2 = sum(uvs[k][0]*uvs[(k+1)%len(uvs)][1] - uvs[(k+1)%len(uvs)][0]*uvs[k][1] for k in range(len(uvs)))
                if a2 < -1e-7:
                    mirrored_uv_faces += 1
        for lt in bm.calc_loop_triangles():
            f = lt[0].face
            v0, v1, v2 = lt[0].vert.co.copy(), lt[1].vert.co.copy(), lt[2].vert.co.copy()
            cr = (v1 - v0).cross(v2 - v0)
            if 0.5 * cr.length < 1e-7:
                continue
            n = cr.normalized(); d = n.dot(v0)
            bb = (min(v0.x,v1.x,v2.x), max(v0.x,v1.x,v2.x),
                  min(v0.y,v1.y,v2.y), max(v0.y,v1.y,v2.y),
                  min(v0.z,v1.z,v2.z), max(v0.z,v1.z,v2.z))
            mname = mats[f.material_index] if f.material_index < len(mats) else "NONE"
            all_tris.append((oi, o.name, mname, n, d, (v0, v1, v2), bb))

        visited = set()
        for v in bm.verts:
            if v.index in visited:
                continue
            comp_v = []; comp_f = set()
            q = deque([v]); visited.add(v.index)
            while q:
                cur = q.popleft(); comp_v.append(cur)
                for e in cur.link_edges:
                    nb = e.other_vert(cur)
                    if nb.index not in visited:
                        visited.add(nb.index); q.append(nb)
                    for f in e.link_faces:
                        comp_f.add(f)
            if not comp_f:
                continue
            if all(len(e.link_faces) == 2 for f in comp_f for e in f.edges):
                c0 = sum((cv.co for cv in comp_v), Vector()) / len(comp_v)
                vol = 0.0
                for f in comp_f:
                    fvs = [fv.co - c0 for fv in f.verts]
                    for k in range(1, len(fvs) - 1):
                        vol += fvs[0].dot(fvs[k].cross(fvs[k + 1])) / 6.0
                if vol < -1e-7:
                    inverted_shells.append({"obj": o.name, "vol": round(vol, 6)})
            vmap = {cv.index: idx for idx, cv in enumerate(comp_v)}
            pts = [cv.co.copy() for cv in comp_v]
            polys_idx = []
            for f in comp_f:
                fvs = [vmap[fv.index] for fv in f.verts]
                for k in range(1, len(fvs) - 1):
                    polys_idx.append((fvs[0], fvs[k], fvs[k + 1]))
            mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            islands.append({"obj": o.name, "pts": pts, "bvh": BVHTree.FromPolygons(pts, polys_idx),
                            "mn": mn, "mx": mx, "z_min": mn.z, "center": (mn + mx) * 0.5})
        bm.free()

    # Exact Verifier-3 3-category coplanar SAT at 4mm and 6mm (>= 0.1 cm^2)
    def run_sat(tol_mm):
        tol = tol_mm / 1000.0
        buckets = defaultdict(list)
        for idx, t in enumerate(all_tris):
            n = t[3]
            if n.x < -1e-4 or (abs(n.x) <= 1e-4 and n.y < -1e-4) or (abs(n.x) <= 1e-4 and abs(n.y) <= 1e-4 and n.z < 0):
                cn = -n; cd = -t[4]
            else:
                cn = n; cd = t[4]
            key = (round(cn.x * 20), round(cn.y * 20), round(cn.z * 20))
            db = int(math.floor(cd / (tol * 2.0)))
            buckets[(key, db)].append(idx); buckets[(key, db + 1)].append(idx)
        seen = set(); diff_mat = cross_obj = same_obj = 0; samples = []
        for idxs in buckets.values():
            if len(idxs) < 2: continue
            s = sorted(idxs, key=lambda i: all_tris[i][6][0])
            for a in range(len(s)):
                i = s[a]; ti = all_tris[i]; bi = ti[6]
                for b in range(a + 1, len(s)):
                    j = s[b]; tj = all_tris[j]; bj = tj[6]
                    if bj[0] > bi[1] + tol: break
                    if bj[2] > bi[3] + tol or bi[2] > bj[3] + tol or bj[4] > bi[5] + tol or bi[4] > bj[5] + tol: continue
                    pair = (i, j) if i < j else (j, i)
                    if pair in seen: continue
                    seen.add(pair)
                    dot = ti[3].dot(tj[3])
                    if dot < 0.995: continue
                    if abs(ti[4] - tj[4]) > tol: continue
                    ar = _tri_2d_overlap_area(ti[5], tj[5], ti[3])
                    if ar < 1e-5: continue
                    if ti[2] != tj[2]: diff_mat += 1; cat = "diff_mat"
                    elif ti[0] != tj[0]: cross_obj += 1; cat = "cross_obj"
                    else: same_obj += 1; cat = "same_obj"
                    if len(samples) < 12:
                        mid = (ti[5][0] + ti[5][1] + ti[5][2]) / 3.0
                        samples.append({"cat": cat, "a": ti[1], "ma": ti[2], "b": tj[1], "mb": tj[2],
                                        "pos": [round(mid.x,2), round(mid.y,2), round(mid.z,2)], "cm2": round(ar*1e4, 2)})
        return {"diff_mat": diff_mat, "cross_obj": cross_obj, "same_obj": same_obj, "total": diff_mat+cross_obj+same_obj, "samples": samples}

    # Exact Verifier-3 symmetric surface-to-surface BVH BFS floating check
    def run_bfs(tol_mm, ground_z):
        tol = tol_mm / 1000.0
        n_isl = len(islands)
        grounded = [False] * n_isl
        q = deque()
        for idx, isl in enumerate(islands):
            if isl["z_min"] <= ground_z:
                grounded[idx] = True; q.append(idx)
        cell = 2.0; grid = defaultdict(list)
        for idx, isl in enumerate(islands):
            for gx in range(int(math.floor((isl["mn"].x - tol)/cell)), int(math.floor((isl["mx"].x + tol)/cell))+1):
                for gy in range(int(math.floor((isl["mn"].y - tol)/cell)), int(math.floor((isl["mx"].y + tol)/cell))+1):
                    for gz in range(int(math.floor((isl["mn"].z - tol)/cell)), int(math.floor((isl["mx"].z + tol)/cell))+1):
                        grid[(gx, gy, gz)].append(idx)
        def conn(a_i, b_i):
            a = islands[a_i]; b = islands[b_i]
            if a["mx"].x + tol < b["mn"].x or b["mx"].x + tol < a["mn"].x: return False
            if a["mx"].y + tol < b["mn"].y or b["mx"].y + tol < a["mn"].y: return False
            if a["mx"].z + tol < b["mn"].z or b["mx"].z + tol < a["mn"].z: return False
            if a["bvh"].overlap(b["bvh"]): return True
            for p in a["pts"]:
                _, _, _, d = b["bvh"].find_nearest(p, tol)
                if d is not None and d <= tol: return True
            for p in b["pts"]:
                _, _, _, d = a["bvh"].find_nearest(p, tol)
                if d is not None and d <= tol: return True
            return False
        while q:
            cur = q.popleft(); isl = islands[cur]; cands = set()
            for gx in range(int(math.floor((isl["mn"].x - tol)/cell)), int(math.floor((isl["mx"].x + tol)/cell))+1):
                for gy in range(int(math.floor((isl["mn"].y - tol)/cell)), int(math.floor((isl["mx"].y + tol)/cell))+1):
                    for gz in range(int(math.floor((isl["mn"].z - tol)/cell)), int(math.floor((isl["mx"].z + tol)/cell))+1):
                        for nb in grid[(gx, gy, gz)]:
                            if not grounded[nb]: cands.add(nb)
            for nb in cands:
                if conn(cur, nb):
                    grounded[nb] = True; q.append(nb)
        flt = [{"obj": islands[i]["obj"], "center": [round(islands[i]["center"].x,2), round(islands[i]["center"].y,2), round(islands[i]["z_min"],3)]}
               for i, g in enumerate(grounded) if not g]
        return {"count": len(flt), "samples": flt[:12]}

    sat4 = run_sat(4.0)
    sat6 = run_sat(6.0)
    bfs18 = run_bfs(18.0, 0.12)
    bfs25 = run_bfs(25.0, 0.025)

    res = {
        "asset_id": ASSET_ID,
        "sha256": _sha256(BLEND_PATH),
        "mesh_objects": len(mesh_objs),
        "light_objects": len(light_objs),
        "total_islands": len(islands),
        "bounds_m": bounds,
        "bounds_ok": bounds_ok,
        "stray_objects": stray_objs,
        "massing_datablocks": massing_dbs,
        "font_datablocks": font_dbs,
        "unpacked_images": unpacked_imgs,
        "bad_image_paths": bad_img_paths,
        "flat_2node_materials": flat_2node_mats,
        "bad_object_coord_brick_mats": bad_obj_brick_mats,
        "visible_lights": visible_lights,
        "inverted_closed_shells": inverted_shells,
        "mirrored_uv_faces": mirrored_uv_faces,
        "total_uv_faces": total_uv_faces,
        "sat_4mm": sat4,
        "sat_6mm": sat6,
        "bfs_floating_18mm_z12": bfs18,
        "bfs_floating_25mm_z025": bfs25,
    }
    print(json.dumps(res, indent=2))
    with open(os.path.join(OUT_DIR, "metadata.json"), "w") as f:
        json.dump(res, f, indent=2)
    return res


def setup_cycles_render():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    sc.cycles.device = "GPU"
    sc.cycles.samples = 32
    sc.cycles.use_denoising = True
    sc.cycles.use_auto_tile = True
    sc.cycles.tile_size = 512
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = 1152
    sc.render.resolution_y = 720
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.0

    w = bpy.data.worlds.new("Audit_Daylight")
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.95
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "HOSEK_WILKIE"
    sky.sun_direction = Vector((0.45, -0.58, 0.68)).normalized()
    sky.turbidity = 2.0
    sky.ground_albedo = 0.30
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.world = w

    sun_d = bpy.data.lights.new("_AuditSun", type="SUN")
    sun_d.energy = 4.2
    sun_d.color = (1.0, 0.96, 0.90)
    sun_d.angle = math.radians(1.2)
    sun_o = bpy.data.objects.new("_AuditSun", sun_d)
    sun_o.rotation_euler = (math.radians(48.0), math.radians(12.0), math.radians(38.0))
    sc.collection.objects.link(sun_o)

    bpy.ops.mesh.primitive_plane_add(size=240.0, location=(0.0, 0.0, -0.01))
    gp = bpy.context.active_object
    gp.name = "_TempGround"
    gm = bpy.data.materials.new("_TempGroundMat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.18, 0.22, 0.14, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gm)

    cam_data = bpy.data.cameras.new("_AuditCam")
    cam_obj = bpy.data.objects.new("_AuditCam", cam_data)
    sc.collection.objects.link(cam_obj)
    sc.camera = cam_obj
    return cam_obj


def _aim_cam(cam, pos, target, lens=28.0, ortho_scale=None):
    cam.location = Vector(pos)
    direction = Vector(target) - Vector(pos)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam.data.type = "ORTHO"; cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = "PERSP"; cam.data.lens = lens


def render_suite():
    cam = setup_cycles_render()
    sc = bpy.context.scene
    shots = [
        # --- Exterior + Exact Verifier-3 Probe Matches ---
        ("01_ext_sw_to_se_hero",              ( 34.0, -68.0, 11.5), (  1.0, -18.0,  7.5), 32.0, None),
        ("02_ext_se_drone_oblique",           ( 58.0, -62.0, 32.0), (  2.0,  -4.0,  7.0), 34.0, None),
        ("03_ext_south_elevation",            (  0.0, -82.0,  9.5), (  0.0, -32.0,  8.5), 42.0, None),
        ("04_ext_east_elevation",             ( 85.0,   0.0, 12.0), ( 15.0,   0.0,  7.5), 38.0, None),
        ("05_ext_west_elevation",             (-82.0,  -4.0, 10.5), (-16.0,  -4.0,  7.5), 38.0, None),
        ("06_ext_north_elevation",            (  1.0,  80.0,  9.0), (  1.0,  38.0,  6.5), 40.0, None),
        ("07_ext_nw_loading_portal_probe",    (-28.0,  27.4,  2.8), (-15.8,  27.4,  2.6), 34.0, None),
        ("08_ext_3f_trellis_junction_probe",  ( 10.5, -43.5, 13.5), (  3.5, -30.5, 13.5), 34.0, None),
        ("09_ext_roof_ortho",                 (  0.0,   0.0, 95.0), (  0.0,   0.0, 10.0), 35.0, 86.0),
        ("10_ext_south_entry_threshold_probe",(  9.2, -39.5,  2.2), (  9.2, -31.5,  2.0), 32.0, None),
        ("11_ext_closeup_east_highbay",       ( 34.0,  -4.2,  4.8), ( 12.0,  -4.2,  4.8), 32.0, None),
        ("12_ext_closeup_north_kalwall",      ( 18.0,  56.0, 13.0), (  2.0,  36.0,  7.5), 34.0, None),
        # --- Interior Hero Rooms + Exact Verifier-3 Probe Matches ---
        ("13_int_l1_atrium_lobby_stair",      ( 12.4, -31.4,  1.8), (  7.0, -23.5,  2.4), 20.0, None),
        ("14_int_l1_highbay_east_to_west",    ( 10.5,  -4.2,  2.6), ( -9.0,  -4.2,  3.8), 22.0, None),
        ("15_int_l1_engine_cell_probe",       ( -6.2,  30.6,  2.0), ( -3.5,  37.8,  2.2), 22.0, None),
        ("16_int_l1_thermal_psychrometric",   ( 15.8,   4.5,  2.1), (  6.0,  14.2,  1.9), 22.0, None),
        ("17_int_l1_pbe_control_simulator",   ( 14.5, -37.2,  1.8), ( 18.2, -29.0,  1.4), 22.0, None),
        ("18_int_l1_restrooms_vanity",        ( -3.6, -13.5,  1.6), ( -1.5, -12.0,  1.3), 24.0, None),
        ("19_int_l2_south_collab_lounge",     ( 12.2, -25.0,  6.3), (  6.8, -30.5,  6.2), 22.0, None),
        ("20_int_l2_pbe_anechoic_probe",      ( 20.2, -36.2,  6.4), ( 15.5, -29.0,  6.2), 20.0, None),
        ("21_int_l3_living_labs_double_skin", (-19.2, -18.0, 11.8), (  4.0, -28.0, 11.2), 22.0, None),
        ("22_int_l3_penthouse_ahu",           (  7.2,  -8.2, 12.2), ( -4.0,   4.0, 11.2), 20.0, None),
    ]

    for name, pos, tgt, lens, oscale in shots:
        if SHOT_FILTER and name not in SHOT_FILTER:
            continue
        sun_o = bpy.data.objects.get("_AuditSun")
        if sun_o:
            if name.startswith(("06_ext_north", "12_ext_closeup_north")):
                sun_o.rotation_euler = (math.radians(52.0), math.radians(10.0), math.radians(-145.0))
            elif name.startswith(("05_ext_west", "07_ext_nw")):
                sun_o.rotation_euler = (math.radians(50.0), math.radians(10.0), math.radians(125.0))
            else:
                sun_o.rotation_euler = (math.radians(48.0), math.radians(12.0), math.radians(38.0))
        sc.view_settings.exposure = 0.35 if int(name[:2]) >= 13 else 0.0
        if name == "09_ext_roof_ortho":
            sc.render.resolution_x = 768; sc.render.resolution_y = 1152
        else:
            sc.render.resolution_x = 1152; sc.render.resolution_y = 720
        _aim_cam(cam, pos, tgt, lens=lens, ortho_scale=oscale)
        sc.render.filepath = os.path.join(OUT_DIR, f"{name}.png")
        bpy.ops.render.render(write_still=True)

    # 3 Uncropped Top-Down Floorplan Cutaways (portrait 768x1152, ortho_scale=86.0)
    sc.render.resolution_x = 768
    sc.render.resolution_y = 1152
    sc.view_settings.exposure = 0.25
    cutaways = [("23_cutaway_level1", 3.60), ("24_cutaway_level2", 8.60), ("25_cutaway_level3", 13.80)]
    cam_z = 90.0
    for name, cut_z in cutaways:
        if SHOT_FILTER and name not in SHOT_FILTER:
            continue
        _aim_cam(cam, (0.0, 0.0, cam_z), (0.0, 0.0, 0.0), ortho_scale=86.0)
        cam.data.clip_start = cam_z - cut_z
        cam.data.clip_end = 150.0
        sc.render.filepath = os.path.join(OUT_DIR, f"{name}.png")
        bpy.ops.render.render(write_still=True)
    cam.data.clip_start = 0.1


res = run_strict_audit()
if not NO_RENDER:
    render_suite()
