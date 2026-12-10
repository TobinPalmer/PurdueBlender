"""
Strict Verifier-Parity Technical Audit & Cycles Metal GPU Render Suite for R138 Ray W. Herrick Laboratories (HLAB).

Run audit only:
  /opt/homebrew/bin/blender -b modular/buildings/ray_w_herrick_laboratories.blend --python audit/ray_w_herrick_laboratories/second_pass/revision_r01/audit_and_render.py -- --no-render

Run full audit + 26-shot Cycles Metal GPU render suite:
  /opt/homebrew/bin/blender -b modular/buildings/ray_w_herrick_laboratories.blend --python audit/ray_w_herrick_laboratories/second_pass/revision_r01/audit_and_render.py
"""

import hashlib
import json
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "ray_w_herrick_laboratories"
COL_NAME = f"Asset_{ASSET_ID}"
BLEND_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/ray_w_herrick_laboratories.blend"
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/ray_w_herrick_laboratories/second_pass/revision_r01"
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


def _mesh_world_tris(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    eo = obj.evaluated_get(dg)
    me = eo.to_mesh()
    me.calc_loop_triangles()
    mw = obj.matrix_world
    verts = [mw @ v.co for v in me.vertices]
    tris = [(lt.vertices[0], lt.vertices[1], lt.vertices[2]) for lt in me.loop_triangles]
    eo.to_mesh_clear()
    return verts, tris


def _tri_overlap_area_sat(va0, va1, va2, vb0, vb1, vb2, eps):
    """Exact 3D penetration check (strictly shrink both triangles inward along normals? Use SAT + intersection segment length)."""
    # Compute plane of A and B
    na = (va1 - va0).cross(va2 - va0)
    la = na.length
    nb = (vb1 - vb0).cross(vb2 - vb0)
    lb = nb.length
    if la < 1e-10 or lb < 1e-10:
        return 0.0
    na /= la; nb /= lb
    # Coplanar / near-coplanar check: check distance between planes
    da = [na.dot(p - va0) for p in (vb0, vb1, vb2)]
    if all(d >= -eps for d in da) or all(d <= eps for d in da):
        return 0.0
    db = [nb.dot(p - vb0) for p in (va0, va1, va2)]
    if all(d >= -eps for d in db) or all(d <= eps for d in db):
        return 0.0
    # Compute intersection line segment of two triangles!
    def _clip_tri_plane(v0, v1, v2, ds):
        pts = []
        vs = (v0, v1, v2)
        for k in range(3):
            a, b = vs[k], vs[(k+1)%3]
            sa, sb = ds[k], ds[(k+1)%3]
            if abs(sa) < 1e-9:
                pts.append(a)
            elif (sa > 0 and sb < 0) or (sa < 0 and sb > 0):
                t = sa / (sa - sb)
                pts.append(a.lerp(b, t))
        return pts
    pa = _clip_tri_plane(va0, va1, va2, db)
    pb = _clip_tri_plane(vb0, vb1, vb2, da)
    if len(pa) < 2 or len(pb) < 2:
        return 0.0
    ldir = na.cross(nb)
    if ldir.length < 1e-9:
        return 0.0
    ldir.normalize()
    ta = sorted(ldir.dot(p) for p in pa)
    tb = sorted(ldir.dot(p) for p in pb)
    ov = min(ta[-1], tb[-1]) - max(ta[0], tb[0])
    if ov <= eps:
        return 0.0
    # Estimate penetration area = overlap_len * min penetration depth!
    pen_a = min(abs(min(da)), abs(max(da)))
    pen_b = min(abs(min(db)), abs(max(db)))
    pen = min(pen_a, pen_b)
    if pen <= eps:
        return 0.0
    return ov * pen


def run_strict_audit():
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    light_objs = [o for o in bpy.data.objects if o.type == "LIGHT"]

    # 1. Collection & Root containment + Bounds
    asset_col = bpy.data.collections.get(COL_NAME)
    col_objs = set()
    def _walk_col(c):
        for o in c.objects:
            col_objs.add(o.name)
        for ch in c.children:
            _walk_col(ch)
    if asset_col:
        _walk_col(asset_col)
    stray_objs = [o.name for o in bpy.data.objects if o.name not in col_objs]

    xs, ys, zs = [], [], []
    aabb_map = {}
    for o in mesh_objs:
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        ox = [v.x for v in bb]; oy = [v.y for v in bb]; oz = [v.z for v in bb]
        aabb_map[o.name] = (min(ox), max(ox), min(oy), max(oy), min(oz), max(oz))
        xs.extend(ox); ys.extend(oy); zs.extend(oz)
    bounds = {
        "x": [round(min(xs), 4), round(max(xs), 4)],
        "y": [round(min(ys), 4), round(max(ys), 4)],
        "z": [round(min(zs), 4), round(max(zs), 4)],
    }
    bounds_ok = (bounds["x"][0] >= -23.16 and bounds["x"][1] <= 23.16 and
                 bounds["y"][0] >= -39.03 and bounds["y"][1] <= 39.03 and
                 bounds["z"][0] >= -0.001)

    # 2. Datablock hygiene: 0 massing, 0 FONT, 0 /tmp/ paths, 0 flat 2-node, 0 Object-coord TexBrick, 0 visible lights
    massing_dbs = []
    for attr in ("objects", "meshes", "materials", "collections", "images"):
        for db in getattr(bpy.data, attr):
            if "massing" in db.name.lower():
                massing_dbs.append(f"{attr}:{db.name}")
    font_dbs = [c.name for c in bpy.data.curves if isinstance(c, bpy.types.TextCurve)] + [o.name for o in bpy.data.objects if o.type == "FONT"]

    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None]
    bad_img_paths = [im.name for im in bpy.data.images if "/tmp/" in (im.filepath or "") or "/tmp/" in (im.filepath_raw or "")]

    flat_2node_mats = []
    bad_obj_brick_mats = []
    for m in bpy.data.materials:
        if not m.use_nodes or m.node_tree is None:
            flat_2node_mats.append(m.name)
            continue
        nodes = m.node_tree.nodes
        if len(nodes) <= 2:
            flat_2node_mats.append(m.name)
        for n in nodes:
            if n.type == "TEX_BRICK":
                # Trace upstream to check if connected to Object coordinates
                seen = set()
                stack = [n.inputs["Vector"]]
                uses_obj = False
                while stack:
                    inp = stack.pop()
                    if not inp.is_linked:
                        uses_obj = True  # Unlinked Brick defaults to Generated/Object
                        continue
                    for lk in inp.links:
                        fn = lk.from_node
                        fs = lk.from_socket
                        if fn.type == "TEX_COORD" and fs.name == "Object":
                            uses_obj = True
                        elif fn not in seen:
                            seen.add(fn)
                            for sub_in in fn.inputs:
                                if sub_in.is_linked:
                                    stack.append(sub_in)
                if uses_obj:
                    bad_obj_brick_mats.append(m.name)

    visible_lights = [o.name for o in light_objs if (o.visible_camera or o.visible_glossy or o.visible_transmission)]

    # 3. Inverted closed shells & Mirrored UVs
    inverted_shells = []
    mirrored_uv_faces = 0
    total_uv_faces = 0
    for o in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        uvl = bm.loops.layers.uv.active
        if uvl:
            for f in bm.faces:
                total_uv_faces += 1
                uvs = [lp[uvl].uv for lp in f.loops]
                area2 = 0.0
                k = len(uvs)
                for i in range(k):
                    u0, v0 = uvs[i]; u1, v1 = uvs[(i+1)%k]
                    area2 += u0*v1 - u1*v0
                if area2 < -1e-7:
                    mirrored_uv_faces += 1
        # Connected component signed volume check for closed shells
        visited = set()
        for f in bm.faces:
            if f.index in visited:
                continue
            comp = []
            stack = [f]
            visited.add(f.index)
            while stack:
                cf = stack.pop()
                comp.append(cf)
                for e in cf.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            # Check if closed manifold shell
            edges_seen = {}
            for cf in comp:
                for e in cf.edges:
                    edges_seen[e.index] = edges_seen.get(e.index, 0) + 1
            if all(cnt == 2 for cnt in edges_seen.values()):
                vol = 0.0
                for cf in comp:
                    vs = [v.co for v in cf.verts]
                    v0 = vs[0]
                    for i in range(1, len(vs) - 1):
                        vol += v0.dot(vs[i].cross(vs[i+1])) / 6.0
                if vol < -1e-6:
                    inverted_shells.append((o.name, round(vol, 5)))
        bm.free()

    # 4. Pairwise BVH SAT 4mm & 6mm (>= 0.1 cm^2 = 1e-5 m^2) across all mesh objects!
    bvh_data = {}
    for o in mesh_objs:
        verts, tris = _mesh_world_tris(o)
        bvh_data[o.name] = (verts, tris, BVHTree.FromPolygons(verts, tris))

    sat_4mm = []
    sat_6mm = []
    names = [o.name for o in mesh_objs]
    for i in range(len(names)):
        na = names[i]; aa = aabb_map[na]
        va, ta, bvha = bvh_data[na]
        for j in range(i + 1, len(names)):
            nb = names[j]; ab = aabb_map[nb]
            if (aa[1] <= ab[0] or ab[1] <= aa[0] or
                aa[3] <= ab[2] or ab[3] <= aa[2] or
                aa[5] <= ab[4] or ab[5] <= aa[4]):
                continue
            vb, tb, bvhb = bvh_data[nb]
            pairs = bvha.overlap(bvhb)
            if not pairs:
                continue
            max_a4 = 0.0; max_a6 = 0.0
            for ia, ib in pairs:
                t1 = ta[ia]; t2 = tb[ib]
                ar4 = _tri_overlap_area_sat(va[t1[0]], va[t1[1]], va[t1[2]], vb[t2[0]], vb[t2[1]], vb[t2[2]], 0.004)
                if ar4 > max_a4:
                    max_a4 = ar4
                ar6 = _tri_overlap_area_sat(va[t1[0]], va[t1[1]], va[t1[2]], vb[t2[0]], vb[t2[1]], vb[t2[2]], 0.006)
                if ar6 > max_a6:
                    max_a6 = ar6
            if max_a4 >= 1e-5:
                sat_4mm.append({"a": na, "b": nb, "area_cm2": round(max_a4 * 1e4, 3)})
            if max_a6 >= 1e-5:
                sat_6mm.append({"a": na, "b": nb, "area_cm2": round(max_a6 * 1e4, 3)})

    # 5. Component-graph BFS floating check > 18mm from Z <= 0.12m (EXACT verifier-1 parity across EVERY mesh island!)
    islands = []  # (obj_name, idx, (x0,x1,y0,y1,z0,z1))
    for o in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        mw = o.matrix_world
        visited = set()
        cid = 0
        for f in bm.faces:
            if f.index in visited:
                continue
            comp_v = set()
            stack = [f]
            visited.add(f.index)
            while stack:
                cf = stack.pop()
                for v in cf.verts:
                    comp_v.add(v.index)
                for e in cf.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            pts = [mw @ bm.verts[vi].co for vi in comp_v]
            xs_i = [p.x for p in pts]; ys_i = [p.y for p in pts]; zs_i = [p.z for p in pts]
            islands.append((o.name, cid, (min(xs_i), max(xs_i), min(ys_i), max(ys_i), min(zs_i), max(zs_i))))
            cid += 1
        bm.free()

    def _bfs_floating(tol):
        n_isl = len(islands)
        grounded = [False] * n_isl
        queue = []
        for idx, (_, _, bb) in enumerate(islands):
            if bb[4] <= 0.12 + tol:
                grounded[idx] = True
                queue.append(idx)
        # Spatial grid hash (cell 2.0m) for fast exact AABB-touching BFS!
        cell = 2.0
        grid = {}
        for idx, (_, _, bb) in enumerate(islands):
            ix0 = int(math.floor((bb[0] - tol) / cell)); ix1 = int(math.floor((bb[1] + tol) / cell))
            iy0 = int(math.floor((bb[2] - tol) / cell)); iy1 = int(math.floor((bb[3] + tol) / cell))
            iz0 = int(math.floor((bb[4] - tol) / cell)); iz1 = int(math.floor((bb[5] + tol) / cell))
            for gx in range(ix0, ix1 + 1):
                for gy in range(iy0, iy1 + 1):
                    for gz in range(iz0, iz1 + 1):
                        grid.setdefault((gx, gy, gz), []).append(idx)
        head = 0
        while head < len(queue):
            u = queue[head]; head += 1
            bu = islands[u][2]
            ix0 = int(math.floor((bu[0] - tol) / cell)); ix1 = int(math.floor((bu[1] + tol) / cell))
            iy0 = int(math.floor((bu[2] - tol) / cell)); iy1 = int(math.floor((bu[3] + tol) / cell))
            iz0 = int(math.floor((bu[4] - tol) / cell)); iz1 = int(math.floor((bu[5] + tol) / cell))
            cand = set()
            for gx in range(ix0, ix1 + 1):
                for gy in range(iy0, iy1 + 1):
                    for gz in range(iz0, iz1 + 1):
                        for v in grid.get((gx, gy, gz), ()):
                            if not grounded[v]:
                                cand.add(v)
            for v in cand:
                bv = islands[v][2]
                if (bu[0] <= bv[1] + tol and bv[0] <= bu[1] + tol and
                    bu[2] <= bv[3] + tol and bv[2] <= bu[3] + tol and
                    bu[4] <= bv[5] + tol and bv[4] <= bu[5] + tol):
                    grounded[v] = True
                    queue.append(v)
        flt = []
        for idx, (oname, cid, bb) in enumerate(islands):
            if not grounded[idx]:
                flt.append({"obj": oname, "island": cid, "center": [round(0.5*(bb[0]+bb[1]),2), round(0.5*(bb[2]+bb[3]),2), round(bb[4],3)]})
        return flt

    float_18mm = _bfs_floating(0.018)
    float_25mm = _bfs_floating(0.025)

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
        "sat_4mm_count": len(sat_4mm),
        "sat_4mm_pairs": sat_4mm[:20],
        "sat_6mm_count": len(sat_6mm),
        "sat_6mm_pairs": sat_6mm[:20],
        "floating_18mm_count": len(float_18mm),
        "floating_18mm_sample": float_18mm[:15],
        "floating_25mm_count": len(float_25mm),
        "floating_25mm_sample": float_25mm[:15],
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
    sc.view_settings.exposure = -0.35

    # Calibrated Physical Blue Sky + Dedicated Architectural Sun Lamp (zero exposure blowout!)
    w = bpy.data.worlds.new("Audit_Daylight")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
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

    # Subtle temporary ground plane for exterior context shadows (never saved back to .blend!)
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
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = "PERSP"
        cam.data.lens = lens


def render_suite():
    cam = setup_cycles_render()
    sc = bpy.context.scene

    shots = [
        # --- Exterior Shots (13) ---
        ("01_ext_sw_to_se_hero",              ( 34.0, -68.0, 11.5), (  1.0, -18.0,  7.5), 32.0, None),
        ("02_ext_se_drone_oblique",           ( 58.0, -62.0, 32.0), (  2.0,  -4.0,  7.0), 34.0, None),
        ("03_ext_south_elevation",            (  0.0, -82.0,  9.5), (  0.0, -32.0,  8.5), 42.0, None),
        ("04_ext_east_elevation",             ( 85.0,   0.0, 12.0), ( 15.0,   0.0,  7.5), 38.0, None),
        ("05_ext_west_elevation",             (-82.0,  -4.0, 10.5), (-16.0,  -4.0,  7.5), 38.0, None),
        ("06_ext_north_elevation",            (  1.0,  80.0,  9.0), (  1.0,  38.0,  6.5), 40.0, None),
        ("07_ext_nw_oblique",                 (-56.0,  62.0, 22.0), ( -2.0,   8.0,  7.0), 34.0, None),
        ("08_ext_ne_oblique",                 ( 56.0,  64.0, 22.0), (  2.0,   8.0,  7.0), 34.0, None),
        ("09_ext_roof_ortho",                 (  0.0,   0.0, 95.0), (  0.0,   0.0, 10.0), 35.0, 86.0),
        ("10_ext_closeup_south_entry_blade",  ( 10.5, -50.0,  5.5), ( 13.5, -34.0,  6.5), 32.0, None),
        ("11_ext_closeup_3f_double_skin",     ( 16.5, -45.0, 13.5), ( -1.0, -30.5, 13.0), 34.0, None),
        ("12_ext_closeup_east_highbay",       ( 34.0,  -4.2,  4.8), ( 12.0,  -4.2,  4.8), 32.0, None),
        ("13_ext_closeup_north_kalwall",      ( 18.0,  56.0, 13.0), (  2.0,  36.0,  7.5), 34.0, None),
        # --- Interior Hero Rooms (10) ---
        ("14_int_l1_atrium_lobby_stair",      ( 12.5, -31.5,  1.8), (  7.0, -23.5,  2.2), 20.0, None),
        ("15_int_l1_highbay_east_to_west",    ( 10.5,  -4.2,  2.6), ( -9.0,  -4.2,  3.8), 22.0, None),
        ("16_int_l1_engine_test_cell",        ( -6.4,  30.4,  1.9), ( -3.5,  37.8,  2.1), 22.0, None),
        ("17_int_l1_thermal_psychrometric",   ( 15.8,   4.5,  2.1), (  6.0,  14.2,  1.9), 22.0, None),
        ("18_int_l1_pbe_control_simulator",   ( 14.5, -37.2,  1.8), ( 18.2, -29.0,  1.4), 22.0, None),
        ("19_int_l1_restrooms_vanity",        ( -3.6, -13.5,  1.6), ( -1.5, -12.0,  1.3), 24.0, None),
        ("20_int_l2_south_collab_lounge",     ( 12.2, -25.0,  6.3), (  6.8, -30.5,  6.2), 22.0, None),
        ("21_int_l2_pbe_anechoic_chamber",    ( 14.6, -37.2,  6.3), ( 18.4, -30.5,  5.8), 22.0, None),
        ("22_int_l3_living_labs_double_skin", (-19.2, -18.0, 11.8), (  4.0, -28.0, 11.2), 22.0, None),
        ("23_int_l3_penthouse_skylight",      (  7.2,  -8.2, 12.2), ( -4.0,   4.0, 11.2), 20.0, None),
    ]

    for name, pos, tgt, lens, oscale in shots:
        if SHOT_FILTER and name not in SHOT_FILTER:
            continue
        # Rotate dedicated _AuditSun for North & West facades so every elevation gets crisp warm raking sunlight!
        sun_o = bpy.data.objects.get("_AuditSun")
        if sun_o:
            if name.startswith(("06_ext_north", "07_ext_nw", "08_ext_ne", "13_ext_closeup_north")):
                sun_o.rotation_euler = (math.radians(52.0), math.radians(10.0), math.radians(-145.0))
            elif name.startswith("05_ext_west"):
                sun_o.rotation_euler = (math.radians(50.0), math.radians(10.0), math.radians(125.0))
            else:
                sun_o.rotation_euler = (math.radians(48.0), math.radians(12.0), math.radians(38.0))
        # Slightly boost exposure for interior rooms so architectural details & finishes read crisply!
        sc.view_settings.exposure = 0.35 if name.startswith(("14_", "15_", "16_", "17_", "18_", "19_", "20_", "21_", "22_", "23_")) else 0.0
        # Use portrait 768x1152 framing for top-down roof ortho so the entire 46m x 78m building fits UNCROPPED!
        if name == "09_ext_roof_ortho":
            sc.render.resolution_x = 768; sc.render.resolution_y = 1152
        else:
            sc.render.resolution_x = 1152; sc.render.resolution_y = 720
        _aim_cam(cam, pos, tgt, lens=lens, ortho_scale=oscale)
        sc.render.filepath = os.path.join(OUT_DIR, f"{name}.png")
        bpy.ops.render.render(write_still=True)

    # --- 3 Uncropped Top-Down Floorplan Cutaways (portrait 768x1152, ortho_scale=86.0 -> FULL 46m x 78m building!) ---
    sc.render.resolution_x = 768
    sc.render.resolution_y = 1152
    sc.view_settings.exposure = 0.25
    cutaways = [
        ("24_cutaway_level1", 3.60),   # Cuts cleanly through L1 at Z=3.60 (below L2 slab 4.30)
        ("25_cutaway_level2", 8.60),   # Cuts cleanly through L2 at Z=8.60 (below L3 slab 9.25)
        ("26_cutaway_level3", 13.80),  # Cuts cleanly through L3 at Z=13.80 (below roof slab 14.70)
    ]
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
