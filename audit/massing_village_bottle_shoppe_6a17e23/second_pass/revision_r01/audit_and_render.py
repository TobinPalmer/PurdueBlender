"""Verifier-parity fresh-open forensic audit & Cycles Metal GPU renderer for R230 Village Bottle Shoppe (revision_r01)."""
import bpy
import bmesh
import hashlib
import json
import math
import os
import sys
from collections import deque
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap"
ASSET_ID = "massing_village_bottle_shoppe_6a17e23"
ASSET_PATH = os.path.join(ROOT_DIR, "modular", "buildings", f"{ASSET_ID}.blend")
SOURCE_GIS = os.path.join(
    ROOT_DIR, "audit", ASSET_ID, "second_pass", "sources", "S05_indiana_footprint_409442.json"
)
REV_DIR = os.path.join(ROOT_DIR, "audit", ASSET_ID, "second_pass", "revision_r01")
REND_EXT_DIR = os.path.join(REV_DIR, "renders_exterior")
REND_INT_DIR = os.path.join(REV_DIR, "renders_interior")
os.makedirs(REND_EXT_DIR, exist_ok=True)
os.makedirs(REND_INT_DIR, exist_ok=True)

# Exact GIS Local Frame (matching builder 1:1)
with open(SOURCE_GIS, "r", encoding="utf-8-sig") as f:
    _gis = json.load(f)
_feat = next(ft for ft in _gis["features"] if ft["attributes"]["objectid"] == 409442)
_ring = _feat["geometry"]["rings"][0][:-1]
LAT0, LON0 = 40.4274, -86.9137
SCALE_X = 111412.84 * math.cos(math.radians(LAT0))
_xy = [Vector(((lon - LON0) * SCALE_X, (lat - LAT0) * 111040.0, 0.0)) for lon, lat in _ring]
P_ORIG = _xy[2]
_u_raw = _xy[1] - _xy[2]
_v_raw = _xy[3] - _xy[2]
L, D = _u_raw.length, _v_raw.length
U_VEC = _u_raw.normalized()
V_VEC = Vector((-U_VEC.y, U_VEC.x, 0.0)).normalized()
if V_VEC.dot(_v_raw) < 0:
    V_VEC = -V_VEC
UX, UY = U_VEC.x, U_VEC.y
VX, VY = V_VEC.x, V_VEC.y


def uvz(u, v, z):
    return Vector((P_ORIG.x + u * UX + v * VX, P_ORIG.y + u * UY + v * VY, z))


def w_to_uvz(pt):
    rel = pt - P_ORIG
    return (rel.x * UX + rel.y * UY, rel.x * VX + rel.y * VY, pt.z)


def clip_poly_2d(subject, clip):
    out = list(subject)
    for i in range(len(clip)):
        if not out:
            return []
        a, b = clip[i], clip[(i + 1) % len(clip)]
        edge = (b[0] - a[0], b[1] - a[1])
        inp = out
        out = []
        s = inp[-1]
        for e in inp:
            e_in = edge[0] * (e[1] - a[1]) - edge[1] * (e[0] - a[0]) >= -1e-12
            s_in = edge[0] * (s[1] - a[1]) - edge[1] * (s[0] - a[0]) >= -1e-12
            if e_in:
                if not s_in:
                    out.append(_seg_ix(s, e, a, b))
                out.append(e)
            elif s_in:
                out.append(_seg_ix(s, e, a, b))
            s = e
    return out


def _seg_ix(p1, p2, p3, p4):
    d1x, d1y = p2[0] - p1[0], p2[1] - p1[1]
    d2x, d2y = p4[0] - p3[0], p4[1] - p3[1]
    den = d1x * d2y - d1y * d2x
    if abs(den) < 1e-15:
        return p1
    t = ((p3[0] - p1[0]) * d2y - (p3[1] - p1[1]) * d2x) / den
    return (p1[0] + t * d1x, p1[1] + t * d1y)


def poly_area_2d(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    return 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)))


def run_forensic_audit():
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    with open(ASSET_PATH, "rb") as f:
        raw = f.read()
    sha256 = hashlib.sha256(raw).hexdigest()
    size_bytes = len(raw)

    sc = bpy.context.scene
    colls = list(bpy.data.collections)
    collection_ok = len(colls) == 1 and colls[0].name == f"Asset_{ASSET_ID}"
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")
    root_ok = (
        root is not None
        and root.type == "EMPTY"
        and root.location.length < 1e-6
        and sum(abs(a) for a in root.rotation_euler) < 1e-6
        and (root.scale - Vector((1, 1, 1))).length < 1e-6
    )

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    stray_cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    stray_cf = [o.name for o in bpy.data.objects if o.type in ("CURVE", "FONT", "SURFACE", "META")]
    unparented = [o.name for o in bpy.data.objects if o != root and o.parent != root]
    visible_lights = [o.name for o in lights if o.visible_camera]

    # Bounds
    xs, ys, zs = [], [], []
    for o in meshes:
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            xs.append(w.x)
            ys.append(w.y)
            zs.append(w.z)
    bounds_w = {
        "x": [round(min(xs), 4), round(max(xs), 4)],
        "y": [round(min(ys), 4), round(max(ys), 4)],
        "z": [round(min(zs), 4), round(max(zs), 4)],
    }
    z_ge_0_ok = min(zs) >= -1e-4

    # Images & materials hygiene
    unpacked_images = [im.name for im in bpy.data.images if not im.packed_file]
    bad_image_paths = []
    for im in bpy.data.images:
        if not im.filepath.startswith("//textures/"):
            bad_image_paths.append(f"img:{im.name}={im.filepath}")
        for pf in im.packed_files:
            if not pf.filepath.startswith("//textures/"):
                bad_image_paths.append(f"pf:{im.name}={pf.filepath}")

    flat_2node, tex_wave_wood, obj_tex_brick = [], [], []
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            flat_2node.append(m.name)
            continue
        nds = list(m.node_tree.nodes)
        if len(nds) <= 2:
            flat_2node.append(m.name)
        for n in nds:
            if n.type == "TEX_WAVE" and any(w in m.name.lower() for w in ("wood", "oak", "walnut", "pallet")):
                tex_wave_wood.append(m.name)
            if n.type == "TEX_BRICK":
                for lk in n.inputs["Vector"].links:
                    if lk.from_node.type == "TEX_COORD" and lk.from_socket.name == "Object":
                        obj_tex_brick.append(m.name)

    # Topology, mirrored image UVs, shells, BFS floating, true AABB-sweep exact 2D-clipped SAT
    non_manifold = 0
    smooth_gt65 = 0
    inverted_shells = 0
    mirrored_img_uvs = 0
    total_polys = 0
    total_tris = 0

    all_islands = []   # (obj_name, verts_world, tris_local, aabb_min, aabb_max, grounded)
    sat_polys = []     # (minx, maxx, miny, maxy, minz, maxz, obj_name, pi, mat_name, n_vec, d_val, pts_w)
    bvh_tris_all = []
    bvh_verts_all = []

    img_mat_names = {
        m.name for m in bpy.data.materials
        if m.use_nodes and m.node_tree and any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes)
    }

    for o in meshes:
        mw = o.matrix_world
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        uv_l = bm.loops.layers.uv.active
        mats = [m.name if m else "NONE" for m in o.data.materials]

        total_polys += len(bm.faces)
        for e in bm.edges:
            if not e.is_manifold:
                non_manifold += 1
            elif len(e.link_faces) == 2:
                f0, f1 = e.link_faces
                if f0.smooth and f1.smooth and e.calc_face_angle(0.0) > math.radians(65.0):
                    smooth_gt65 += 1

        # Connected shells per object
        visited = set()
        for f_seed in bm.faces:
            if f_seed.index in visited:
                continue
            q = deque([f_seed])
            visited.add(f_seed.index)
            sh_faces = []
            while q:
                cur = q.popleft()
                sh_faces.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            q.append(nf)
            # Check closed shell signed volume
            is_closed = all(len(e.link_faces) == 2 for f in sh_faces for e in f.edges)
            if is_closed:
                p0 = mw @ sh_faces[0].verts[0].co
                vol6 = 0.0
                for f in sh_faces:
                    vs = [(mw @ v.co) - p0 for v in f.verts]
                    for i in range(1, len(vs) - 1):
                        vol6 += vs[0].dot(vs[i].cross(vs[i + 1]))
                if vol6 < -1e-9:
                    inverted_shells += 1
            # Collect island geometry for exact BVH BFS floating check
            vmap = {}
            iverts = []
            itris = []
            mn = Vector((1e9, 1e9, 1e9))
            mx = Vector((-1e9, -1e9, -1e9))
            for f in sh_faces:
                fvs = []
                for v in f.verts:
                    if v.index not in vmap:
                        vmap[v.index] = len(iverts)
                        wv = mw @ v.co
                        iverts.append(wv)
                        mn.x = min(mn.x, wv.x); mn.y = min(mn.y, wv.y); mn.z = min(mn.z, wv.z)
                        mx.x = max(mx.x, wv.x); mx.y = max(mx.y, wv.y); mx.z = max(mx.z, wv.z)
                    fvs.append(vmap[v.index])
                for i in range(1, len(fvs) - 1):
                    itris.append((fvs[0], fvs[i], fvs[i + 1]))
                    total_tris += 1
            all_islands.append((o.name, iverts, itris, mn, mx))

        # Per-face mirrored image UV check + SAT polygon prep
        for f in bm.faces:
            mname = mats[f.material_index] if f.material_index < len(mats) else "NONE"
            pts_w = [mw @ v.co for v in f.verts]
            # Image UV winding check
            if uv_l and mname in img_mat_names and len(f.loops) >= 3:
                uvs = [lp[uv_l].uv for lp in f.loops]
                uarea = 0.0
                for i in range(1, len(uvs) - 1):
                    uarea += (uvs[i].x - uvs[0].x) * (uvs[i + 1].y - uvs[0].y) - (uvs[i].y - uvs[0].y) * (uvs[i + 1].x - uvs[0].x)
                if uarea < -1e-7:
                    mirrored_img_uvs += 1
            # SAT face record
            n_w = (mw.to_3x3() @ f.normal).normalized()
            d_val = n_w.dot(pts_w[0])
            xs_f = [p.x for p in pts_w]
            ys_f = [p.y for p in pts_w]
            zs_f = [p.z for p in pts_w]
            sat_polys.append((
                min(xs_f), max(xs_f), min(ys_f), max(ys_f), min(zs_f), max(zs_f),
                o.name, f.index, mname, n_w, d_val, pts_w
            ))
        bm.free()

    # Exact Surface-to-Surface BVH BFS Floating Check (18mm & 25mm)
    n_isl = len(all_islands)
    bvhs = [BVHTree.FromPolygons(isl[1], isl[2]) for isl in all_islands]

    def bfs_floating(tol):
        # Grounded seeds: islands touching Z <= 0.025 m
        grounded = [False] * n_isl
        q = deque()
        for i, isl in enumerate(all_islands):
            if isl[3].z <= 0.025:
                grounded[i] = True
                q.append(i)
        # Spatial grid/AABB neighbor search
        while q:
            cur = q.popleft()
            mn_c, mx_c = all_islands[cur][3], all_islands[cur][4]
            bvh_c = bvhs[cur]
            for j in range(n_isl):
                if grounded[j]:
                    continue
                mn_j, mx_j = all_islands[j][3], all_islands[j][4]
                if (mx_c.x + tol < mn_j.x or mn_c.x - tol > mx_j.x or
                    mx_c.y + tol < mn_j.y or mn_c.y - tol > mx_j.y or
                    mx_c.z + tol < mn_j.z or mn_c.z - tol > mx_j.z):
                    continue
                # Exact vertex/surface distance via BVH nearest + overlap
                if bvh_c.overlap(bvhs[j]):
                    grounded[j] = True
                    q.append(j)
                    continue
                hit = False
                for v in all_islands[j][1]:
                    loc, _, _, dist = bvh_c.find_nearest(v, tol)
                    if loc is not None and dist <= tol:
                        hit = True
                        break
                if not hit:
                    bvh_j = bvhs[j]
                    for v in all_islands[cur][1]:
                        loc, _, _, dist = bvh_j.find_nearest(v, tol)
                        if loc is not None and dist <= tol:
                            hit = True
                            break
                if hit:
                    grounded[j] = True
                    q.append(j)
        fl = [
            {"idx": i, "obj": all_islands[i][0], "uvz": [round(x, 3) for x in w_to_uvz(0.5 * (all_islands[i][3] + all_islands[i][4]))], "z_min": round(all_islands[i][3].z, 4)}
            for i in range(n_isl) if not grounded[i]
        ]
        return fl

    fl_18 = bfs_floating(0.018)
    fl_25 = bfs_floating(0.025)

    # True AABB-Sweep Exact 2D-Clipped SAT (4mm & 6mm, dot >= 0.994, overlap >= 0.1 cm^2)
    sat_polys.sort(key=lambda p: p[0])
    sat_4_hits, sat_6_hits = [], []
    n_sp = len(sat_polys)
    for i in range(n_sp):
        a = sat_polys[i]
        ax1_pad = a[1] + 0.0061
        for j in range(i + 1, n_sp):
            b = sat_polys[j]
            if b[0] > ax1_pad:
                break
            if a[3] + 0.0061 < b[2] or b[3] + 0.0061 < a[2]:
                continue
            if a[5] + 0.0061 < b[4] or b[5] + 0.0061 < a[4]:
                continue
            dot = a[9].dot(b[9])
            if dot < 0.994:
                continue
            # Perpendicular plane distance
            n_avg = (a[9] + b[9]).normalized()
            dist = abs(n_avg.dot(b[11][0] - a[11][0]))
            if dist > 0.006:
                continue
            # Project onto 2D plane basis & exact Sutherland-Hodgman clip
            ref = Vector((1, 0, 0)) if abs(n_avg.x) < 0.9 else Vector((0, 1, 0))
            t1 = n_avg.cross(ref).normalized()
            t2 = n_avg.cross(t1).normalized()
            p0 = a[11][0]
            pa = [((p - p0).dot(t1), (p - p0).dot(t2)) for p in a[11]]
            pb = [((p - p0).dot(t1), (p - p0).dot(t2)) for p in b[11]]
            # Ensure both 2D polygons are CCW
            if sum(pa[k][0] * pa[(k + 1) % len(pa)][1] - pa[(k + 1) % len(pa)][0] * pa[k][1] for k in range(len(pa))) < 0:
                pa.reverse()
            if sum(pb[k][0] * pb[(k + 1) % len(pb)][1] - pb[(k + 1) % len(pb)][0] * pb[k][1] for k in range(len(pb))) < 0:
                pb.reverse()
            clipped = clip_poly_2d(pa, pb)
            area_cm2 = poly_area_2d(clipped) * 10000.0
            if area_cm2 >= 0.1:
                rec = {
                    "a": f"{a[6]}#{a[7]}({a[8]})",
                    "b": f"{b[6]}#{b[7]}({b[8]})",
                    "dist_mm": round(dist * 1000.0, 3),
                    "area_cm2": round(area_cm2, 2),
                    "uvz": [round(x, 3) for x in w_to_uvz(a[11][0])],
                }
                sat_6_hits.append(rec)
                if dist <= 0.004:
                    sat_4_hits.append(rec)

    # Sky Leaks Raycast across all 6 interior zones (121 upward hemisphere rays each)
    sky_verts, sky_tris = [], []
    v_off = 0
    for o in meshes:
        mw = o.matrix_world
        me = o.data
        me.calc_loop_triangles()
        for v in me.vertices:
            sky_verts.append(mw @ v.co)
        for lt in me.loop_triangles:
            sky_tris.append((lt.vertices[0] + v_off, lt.vertices[1] + v_off, lt.vertices[2] + v_off))
        v_off += len(me.vertices)
    full_bvh = BVHTree.FromPolygons(sky_verts, sky_tris)
    zones = {
        "Entry_Checkout": uvz(15.2, 14.5, 1.6),
        "Sales_Floor_West": uvz(4.2, 7.0, 1.6),
        "Sales_Floor_Center": uvz(10.2, 7.0, 1.6),
        "WalkIn_Beer_Cave": uvz(22.5, 12.2, 1.6),
        "BOH_Stockroom": uvz(23.0, 5.5, 1.6),
        "Manager_Office": uvz(20.6, 1.8, 1.6),
        "ADA_Restroom": uvz(24.5, 1.6, 1.6),
    }
    sky_leaks = {}
    for zname, orig in zones.items():
        leaks = 0
        for ai in range(11):
            elev = math.radians(10.0 + ai * 8.0)
            for bi in range(11):
                az = 2.0 * math.pi * bi / 11.0
                dvec = Vector((math.cos(elev) * math.cos(az), math.cos(elev) * math.sin(az), math.sin(elev)))
                loc, _, _, _ = full_bvh.ray_cast(orig, dvec)
                if loc is None:
                    leaks += 1
        if leaks > 0:
            sky_leaks[zname] = leaks

    report = {
        "asset_id": ASSET_ID,
        "asset_path": ASSET_PATH,
        "asset_size_bytes": size_bytes,
        "asset_sha256": sha256,
        "blender_version": bpy.app.version_string,
        "scene_name": sc.name,
        "collection_ok": collection_ok,
        "root_ok": root_ok,
        "mesh_count": len(meshes),
        "light_count": len(lights),
        "total_polys": total_polys,
        "total_tris": total_tris,
        "material_count": len(bpy.data.materials),
        "image_count": len(bpy.data.images),
        "bounds_world": bounds_w,
        "z_ge_0_ok": z_ge_0_ok,
        "stray_cameras": stray_cameras,
        "stray_curves_fonts": stray_cf,
        "unparented_objects": unparented,
        "visible_area_lights": visible_lights,
        "unpacked_images": unpacked_images,
        "bad_image_paths": bad_image_paths,
        "flat_2node_mats": flat_2node,
        "tex_wave_wood": tex_wave_wood,
        "obj_tex_brick": obj_tex_brick,
        "mirrored_img_uvs_count": mirrored_img_uvs,
        "non_manifold_edges": non_manifold,
        "smooth_gt65_edges": smooth_gt65,
        "inverted_shells_count": inverted_shells,
        "island_count": n_isl,
        "bvh_bfs_floating_18mm_count": len(fl_18),
        "bvh_bfs_floating_18mm_sample": fl_18[:12],
        "bvh_bfs_floating_25mm_count": len(fl_25),
        "sat_aabb_2d_4mm_count": len(sat_4_hits),
        "sat_aabb_2d_6mm_count": len(sat_6_hits),
        "sat_6mm_sample": sat_6_hits[:15],
        "sky_leaks": sky_leaks,
    }
    out_json = os.path.join(REV_DIR, "audit_report.json")
    with open(out_json, "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))
    return report


def setup_cycles(scene, samples=48, res=(1280, 800)):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.transparent_max_bounces = 12
    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("AuditWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(155.0)
    bg.inputs["Strength"].default_value = 0.22  # True-to-life physical daylight exposure under Blender 5.3 MULTIPLE_SCATTERING!
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Large matte neutral parking/site ground plane at Z=-0.002 (never saved into .blend!)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=90.0)
    for v in bm.verts:
        v.co += uvz(L * 0.5, D * 0.5, -0.002)
    gme = bpy.data.meshes.new("AuditGroundMesh")
    bm.to_mesh(gme)
    bm.free()
    gm = bpy.data.materials.new("AuditGroundMat")
    gm.use_nodes = True
    bs = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = (0.17, 0.175, 0.18, 1.0)
    bs.inputs["Roughness"].default_value = 0.90
    gme.materials.append(gm)
    go = bpy.data.objects.new("AuditGround", gme)
    scene.collection.objects.link(go)
    return sky


def render_views(only_filter=None):
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = bpy.context.scene
    sky = setup_cycles(sc, samples=36, res=(1280, 800))

    cam_data = bpy.data.cameras.new("AuditCam")
    cam = bpy.data.objects.new("AuditCam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam

    def aim(pos_uvz, tgt_uvz, lens=28.0, ortho_scale=None, sun_rot_deg=155.0):
        sky.sun_rotation = math.radians(sun_rot_deg)
        p = uvz(*pos_uvz)
        t = uvz(*tgt_uvz)
        cam.location = p
        cam.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
        if ortho_scale is not None:
            cam_data.type = "ORTHO"
            cam_data.ortho_scale = ortho_scale
        else:
            cam_data.type = "PERSP"
            cam_data.lens = lens

    views = [
        # 8 Exterior Views (covering all 4 elevations, P01/P02 exact re-shoots, aerial & nadir!)
        ("ext_01_nw_front_hero_p01.png", REND_EXT_DIR, (12.0, 39.5, 4.2), (11.5, 16.5, 2.8), 26.0, None, 155.0),
        ("ext_02_nw_sign_windows_p01.png", REND_EXT_DIR, (11.4, 24.8, 1.85), (6.8, 17.5, 2.35), 26.0, None, 155.0),
        ("ext_03_nw_gable_entry_p02.png", REND_EXT_DIR, (15.5, 25.2, 2.0), (15.4, 17.5, 2.45), 28.0, None, 145.0),
        ("ext_04_sw_northwestern_hvac.png", REND_EXT_DIR, (-14.0, 12.5, 3.6), (1.5, 7.5, 2.4), 28.0, None, 195.0),
        ("ext_05_se_rear_hedges.png", REND_EXT_DIR, (15.0, -18.5, 4.0), (13.5, 1.0, 2.5), 28.0, None, 35.0),
        ("ext_06_ne_delivery_door.png", REND_EXT_DIR, (40.0, 10.5, 3.6), (26.5, 7.0, 2.2), 28.0, None, 90.0),
        ("ext_07_aerial_nw_oblique.png", REND_EXT_DIR, (-8.0, 39.0, 22.0), (13.5, 9.0, 2.5), 32.0, None, 155.0),
        ("ext_08_ortho_top_roof_s08.png", REND_EXT_DIR, (13.45, 8.79, 40.0), (13.45, 8.79, 0.0), 35.0, 34.0, 155.0),

        # 9 Interior Views (all 5 zones + clear sightlines!)
        ("int_01_entry_checkout_pos.png", REND_INT_DIR, (15.8, 16.4, 1.65), (14.6, 11.4, 1.35), 22.0, None, 155.0),
        ("int_02_nw_windows_neon_aisles.png", REND_INT_DIR, (12.6, 13.8, 1.65), (8.0, 16.8, 1.85), 22.0, None, 155.0),
        ("int_03_main_spirits_aisles.png", REND_INT_DIR, (7.2, 13.2, 1.75), (8.6, 4.5, 1.40), 22.0, None, 155.0),
        ("int_04_west_wine_reserve_wall.png", REND_INT_DIR, (4.4, 11.6, 1.65), (0.6, 7.6, 1.60), 22.0, None, 155.0),
        ("int_05_south_12door_cooler_bank.png", REND_INT_DIR, (14.5, 2.45, 1.65), (6.5, 1.15, 1.65), 22.0, None, 155.0),
        ("int_06_beer_cave_entrance.png", REND_INT_DIR, (17.55, 9.45, 1.62), (18.90, 12.25, 1.85), 18.0, None, 155.0),
        ("int_07_inside_walkin_beer_cave.png", REND_INT_DIR, (19.6, 12.1, 1.65), (24.6, 11.4, 1.30), 22.0, None, 155.0),
        ("int_08_boh_stockroom_office.png", REND_INT_DIR, (19.5, 5.2, 1.65), (24.5, 6.2, 1.35), 22.0, None, 155.0),
        ("int_09_manager_office_cctv.png", REND_INT_DIR, (19.25, 1.88, 1.55), (21.65, 1.25, 1.28), 19.0, None, 155.0),
        ("int_10_ada_restroom_tiled.png", REND_INT_DIR, (24.5, 2.48, 1.52), (24.2, 0.90, 1.05), 18.0, None, 155.0),
    ]

    for fname, out_d, pos, tgt, lens, ortho, srot in views:
        if only_filter and only_filter not in fname:
            continue
        aim(pos, tgt, lens=lens, ortho_scale=ortho, sun_rot_deg=srot)
        sc.render.filepath = os.path.join(out_d, fname)
        bpy.ops.render.render(write_still=True)
        print("RENDERED", sc.render.filepath)

    # Full Uncropped 1F Floorplan Cutaway (temporary boolean/hide of roof & ACT ceiling > Z=3.45 only during render!)
    if not only_filter or "cut_01" in only_filter:
        for o in bpy.data.objects:
            if o.type == "MESH":
                bm = bmesh.new()
                bm.from_mesh(o.data)
                del_f = [f for f in bm.faces if f.calc_center_median().z > 3.45]
                if del_f:
                    bmesh.ops.delete(bm, geom=del_f, context="FACES")
                    bm.to_mesh(o.data)
                    o.data.update()
                bm.free()
        aim((13.45, 8.79, 36.0), (13.45, 8.79, 0.15), ortho_scale=33.0, sun_rot_deg=155.0)
        sc.render.filepath = os.path.join(REND_INT_DIR, "cut_01_full_retail_floorplan.png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED", sc.render.filepath)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only = next((a.split("=", 1)[1] for a in argv if a.startswith("--only=")), None)
    if "--render-only" in argv:
        render_views(only_filter=only)
    elif "--audit-only" in argv:
        run_forensic_audit()
    else:
        run_forensic_audit()
        render_views(only_filter=only)
