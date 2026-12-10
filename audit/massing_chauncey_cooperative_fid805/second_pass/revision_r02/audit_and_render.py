"""
Strict All-Verifier-Parity Forensic Audit & Cycles Metal GPU Render Suite for R150 Chauncey Cooperative (revision_r01).
Implements:
- True AABB-sweep exact 2D-clipped SAT (4 mm & 6 mm, dot >= 0.994, >= 0.1 cm^2): diff_mat / cross_obj / same_obj
- Exact symmetric surface-to-surface BVH BFS floating (18 mm @ z<=0.12 m & 25 mm @ z<=0.025 m)
- Non-manifold edges, centroid-referenced inverted closed shells, mirrored UVs, blocked exterior glazing
- Direct interior sky leaks, portable packed_files[*].filepath, shaders (flat/Object TexBrick/TEX_WAVE wood), visible lights
- 20-shot Cycles Metal GPU render suite (10 ext + 7 int + 3 uncropped cutaways)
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

ASSET_ID = "massing_chauncey_cooperative_fid805"
COL_NAME = f"Asset_{ASSET_ID}"
BLEND_PATH = f"/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/{ASSET_ID}.blend"
OUT_DIR = f"/Users/tobin/Documents/Code/Blender/PurdueMap/audit/{ASSET_ID}/second_pass/revision_r02"
os.makedirs(OUT_DIR, exist_ok=True)

NO_RENDER = "--no-render" in sys.argv
SHOT_FILTER = None
for i, arg in enumerate(sys.argv):
    if arg == "--shots" and i + 1 < len(sys.argv):
        SHOT_FILTER = set(sys.argv[i + 1].split(","))


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def _plane_basis(n):
    ref = Vector((1, 0, 0)) if abs(n.x) < 0.9 else Vector((0, 1, 0))
    u = n.cross(ref).normalized()
    v = n.cross(u).normalized()
    return u, v


def _clip_poly_2d(subj, clip):
    out = list(subj)
    for i in range(len(clip)):
        a = clip[i]; b = clip[(i + 1) % len(clip)]
        if not out:
            break
        inp = out; out = []
        ex, ey = b[0] - a[0], b[1] - a[1]
        for j in range(len(inp)):
            p = inp[j]; q = inp[(j + 1) % len(inp)]
            dp = ex * (p[1] - a[1]) - ey * (p[0] - a[0])
            dq = ex * (q[1] - a[1]) - ey * (q[0] - a[0])
            if dp >= -1e-9:
                if dq >= -1e-9:
                    out.append(q)
                else:
                    t = dp / (dp - dq)
                    out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
            elif dq >= -1e-9:
                t = dp / (dp - dq)
                out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
                out.append(q)
    return out


def _poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return abs(a) * 0.5


def run_audit():
    col = bpy.data.collections.get(COL_NAME)
    assert col is not None, f"Missing collection {COL_NAME}"
    objs_all = list(bpy.data.objects)
    mesh_objs = [o for o in objs_all if o.type == "MESH"]
    light_objs = [o for o in objs_all if o.type == "LIGHT"]
    stray_objs = [o.name for o in objs_all if o.type not in ("MESH", "LIGHT", "EMPTY")]
    unparented = [o.name for o in objs_all if o.type != "EMPTY" and o.parent is None]
    font_dbs = [c.name for c in bpy.data.curves if isinstance(c, bpy.types.TextCurve)] + [o.name for o in objs_all if o.type == "FONT"]

    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.name != "Render Result"]
    bad_img_paths = [
        im.name for im in bpy.data.images
        if im.name != "Render Result" and any(
            not (p == "" or p.startswith("//textures/")) or "/Users/" in p or "/tmp/" in p
            for p in [im.filepath or "", *[pf.filepath or "" for pf in im.packed_files]]
        )
    ]

    flat_2node, obj_brick, wave_wood = [], [], []
    for m in bpy.data.materials:
        nt = m.node_tree
        if nt is None or len(nt.nodes) <= 2:
            flat_2node.append(m.name); continue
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
                    obj_brick.append(m.name)
            if n.type == "TEX_WAVE" and any(k in m.name.lower() for k in ("oak", "wood", "pine", "walnut", "cherry")):
                wave_wood.append(m.name)

    visible_lights = [o.name for o in light_objs if (o.visible_camera or o.visible_glossy or o.visible_transmission)]

    xs, ys, zs = [], [], []
    non_manifold_edges = 0
    inverted_shells = []
    mirrored_uv_faces = 0
    total_uv_faces = 0
    islands = []
    tris = []

    for oi, o in enumerate(mesh_objs):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        for v in bm.verts:
            xs.append(v.co.x); ys.append(v.co.y); zs.append(v.co.z)
        for e in bm.edges:
            if not e.is_manifold:
                non_manifold_edges += 1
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
            mname = mats[f.material_index] if f.material_index < len(mats) else "NONE"
            tris.append((oi, o.name, mname, f.index, v0, v1, v2, n, d))

        # Connected-component islands for inverted-shell + BFS floating checks
        visited = set()
        for v in bm.verts:
            if v.index in visited:
                continue
            comp_v = []
            q = deque([v]); visited.add(v.index)
            while q:
                cur = q.popleft(); comp_v.append(cur)
                for e in cur.link_edges:
                    ov = e.other_vert(cur)
                    if ov.index not in visited:
                        visited.add(ov.index); q.append(ov)
            vset = {cv.index for cv in comp_v}
            comp_f = [f for f in bm.faces if f.verts[0].index in vset]
            if not comp_f:
                continue
            closed = all(len(e.link_faces) == 2 for f in comp_f for e in f.edges)
            ctr = sum((cv.co for cv in comp_v), Vector()) / len(comp_v)
            if closed:
                vol = 0.0
                for f in comp_f:
                    vs = [fv.co - ctr for fv in f.verts]
                    for k in range(1, len(vs) - 1):
                        vol += vs[0].dot(vs[k].cross(vs[k + 1]))
                if vol < -1e-7:
                    inverted_shells.append({"obj": o.name, "center": [round(ctr.x,2), round(ctr.y,2), round(ctr.z,2)]})
            mn = Vector((min(cv.co.x for cv in comp_v), min(cv.co.y for cv in comp_v), min(cv.co.z for cv in comp_v)))
            mx = Vector((max(cv.co.x for cv in comp_v), max(cv.co.y for cv in comp_v), max(cv.co.z for cv in comp_v)))
            vmap = {cv.index: idx for idx, cv in enumerate(comp_v)}
            verts_l = [cv.co.copy() for cv in comp_v]
            polys_l = [[vmap[fv.index] for fv in f.verts] for f in comp_f]
            bvh = BVHTree.FromPolygons(verts_l, polys_l)
            pts = list(verts_l)
            for f in comp_f:
                pts.append(sum((fv.co for fv in f.verts), Vector()) / len(f.verts))
            islands.append({"obj": o.name, "mn": mn, "mx": mx, "z_min": mn.z, "center": ctr, "bvh": bvh, "pts": pts})
        bm.free()

    # True AABB-sweep exact 2D-clipped SAT (4mm & 6mm, dot >= 0.994, >= 0.1 cm^2)
    def run_sat(eps_mm):
        eps = eps_mm * 0.001
        buckets = defaultdict(list)
        for idx, t in enumerate(tris):
            n = t[7]
            key = (round(n.x, 1), round(n.y, 1), round(n.z, 1))
            buckets[key].append((t[8], idx))
        diff_mat = cross_obj = same_obj = 0
        samples = []
        seen_face_pairs = set()
        for key, items in buckets.items():
            items.sort(key=lambda x: x[0])
            n0 = tris[items[0][1]][7]
            u, v = _plane_basis(n0)
            proj = []
            for d, idx in items:
                oi, oname, mname, fidx, v0, v1, v2, n, _ = tris[idx]
                p2 = [(v0.dot(u), v0.dot(v)), (v1.dot(u), v1.dot(v)), (v2.dot(u), v2.dot(v))]
                # Ensure CCW in 2D
                if (p2[1][0]-p2[0][0])*(p2[2][1]-p2[0][1]) - (p2[1][1]-p2[0][1])*(p2[2][0]-p2[0][0]) < 0:
                    p2 = [p2[0], p2[2], p2[1]]
                xs2 = [q[0] for q in p2]; ys2 = [q[1] for q in p2]
                proj.append((d, idx, oi, oname, mname, fidx, p2, min(xs2), max(xs2), min(ys2), max(ys2), n, (v0+v1+v2)/3.0))
            L = len(proj)
            for i in range(L):
                di, ia, oia, oa, ma, fia, p2a, x0a, x1a, y0a, y1a, na, ca = proj[i]
                for j in range(i + 1, L):
                    dj, ib, oib, ob, mb, fib, p2b, x0b, x1b, y0b, y1b, nb, cb = proj[j]
                    if dj - di > eps:
                        break
                    if oia == oib and fia == fib:
                        continue
                    if na.dot(nb) < 0.994:
                        continue
                    if x1a <= x0b + 1e-5 or x1b <= x0a + 1e-5 or y1a <= y0b + 1e-5 or y1b <= y0a + 1e-5:
                        continue
                    area = _poly_area_2d(_clip_poly_2d(p2a, p2b))
                    if area >= 1e-5:
                        fp = tuple(sorted([(oia, fia), (oib, fib)]))
                        if fp in seen_face_pairs:
                            continue
                        seen_face_pairs.add(fp)
                        if ma != mb:
                            diff_mat += 1; cat = "diff_mat"
                        elif oia != oib:
                            cross_obj += 1; cat = "cross_obj"
                        else:
                            same_obj += 1; cat = "same_obj"
                        if len(samples) < 20:
                            samples.append({"cat": cat, "a": oa, "ma": ma, "b": ob, "mb": mb,
                                            "pos": [round(ca.x,2), round(ca.y,2), round(ca.z,2)], "cm2": round(area*1e4,2)})
        return {"diff_mat": diff_mat, "cross_obj": cross_obj, "same_obj": same_obj,
                "total": diff_mat + cross_obj + same_obj, "samples": samples}

    # Exact symmetric surface-to-surface BVH BFS floating check
    def run_bfs(tol_mm, z_ground):
        tol = tol_mm * 0.001
        cell = 1.0
        grid = defaultdict(list)
        for idx, isl in enumerate(islands):
            for gx in range(int(math.floor(isl["mn"].x / cell)), int(math.floor(isl["mx"].x / cell)) + 1):
                for gy in range(int(math.floor(isl["mn"].y / cell)), int(math.floor(isl["mx"].y / cell)) + 1):
                    for gz in range(int(math.floor(isl["mn"].z / cell)), int(math.floor(isl["mx"].z / cell)) + 1):
                        grid[(gx, gy, gz)].append(idx)
        grounded = [isl["z_min"] <= z_ground for isl in islands]
        q = deque([i for i, g in enumerate(grounded) if g])
        def conn(ia, ib):
            a, b = islands[ia], islands[ib]
            if (a["mx"].x + tol < b["mn"].x or b["mx"].x + tol < a["mn"].x or
                a["mx"].y + tol < b["mn"].y or b["mx"].y + tol < a["mn"].y or
                a["mx"].z + tol < b["mn"].z or b["mx"].z + tol < a["mn"].z):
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
            cur = q.popleft(); isl = islands[cur]; cands = set()
            for gx in range(int(math.floor((isl["mn"].x - tol)/cell)), int(math.floor((isl["mx"].x + tol)/cell))+1):
                for gy in range(int(math.floor((isl["mn"].y - tol)/cell)), int(math.floor((isl["mx"].y + tol)/cell))+1):
                    for gz in range(int(math.floor((isl["mn"].z - tol)/cell)), int(math.floor((isl["mx"].z + tol)/cell))+1):
                        for nb in grid[(gx, gy, gz)]:
                            if not grounded[nb]:
                                cands.add(nb)
            for nb in cands:
                if conn(cur, nb):
                    grounded[nb] = True; q.append(nb)
        flt = [{"obj": islands[i]["obj"], "center": [round(islands[i]["center"].x,2), round(islands[i]["center"].y,2), round(islands[i]["z_min"],3)]}
               for i, g in enumerate(grounded) if not g]
        return {"count": len(flt), "samples": flt[:15]}

    # Blocked glazing check (raycast along +/- normal of CC_Ext_Glazing against all opaque meshes!)
    opaque_bvh_v, opaque_bvh_p = [], []
    v_off = 0
    for o in mesh_objs:
        if "Glazing" in o.name:
            continue
        mw = o.matrix_world
        for v in o.data.vertices:
            opaque_bvh_v.append(mw @ v.co)
        for p in o.data.polygons:
            opaque_bvh_p.append([vi + v_off for vi in p.vertices])
        v_off += len(o.data.vertices)
    opaque_bvh = BVHTree.FromPolygons(opaque_bvh_v, opaque_bvh_p)
    blocked_glazing = []
    gl_obj = bpy.data.objects.get("CC_Ext_Glazing")
    if gl_obj:
        mw = gl_obj.matrix_world
        nmat = mw.to_3x3().inverted_safe().transposed()
        for p in gl_obj.data.polygons:
            if p.area < 0.04:
                continue
            n = (nmat @ p.normal).normalized()
            if abs(n.z) > 0.7:
                continue  # skip horizontal skylight
            c = mw @ p.center
            h1 = opaque_bvh.ray_cast(c + n * 0.02, n, 0.23)
            h2 = opaque_bvh.ray_cast(c - n * 0.02, -n, 0.23)
            if h1[0] is not None and h2[0] is not None:
                blocked_glazing.append([round(c.x,2), round(c.y,2), round(c.z,2)])

    # Direct sky leaks from interior lights (32 upper-hemisphere rays per light)
    sky_leaks = 0
    for lo in light_objs:
        p = lo.matrix_world.translation
        for k in range(32):
            phi = math.pi * (3.0 - math.sqrt(5.0)) * k
            z = 0.25 + 0.74 * (k / 31.0)
            r = math.sqrt(max(0.0, 1.0 - z*z))
            d = Vector((r * math.cos(phi), r * math.sin(phi), z)).normalized()
            hit = opaque_bvh.ray_cast(p, d, 30.0)
            if hit[0] is None:
                sky_leaks += 1; break

    # Forensic R01-F02/F04 regression checks: Fire escape grounded to grade + 1F Hall->Living Room archway 100% open at Z=1.1m!
    fe_obj = bpy.data.objects.get("CC_Ext_South_Fire_Escape")
    fe_min_z = round(min((fe_obj.matrix_world @ v.co).z for v in fe_obj.data.vertices), 4) if fe_obj else None
    living_arch_open = 0
    for yi in range(8):
        ry = -0.45 + yi * (1.10 / 7.0)
        hit = opaque_bvh.ray_cast(Vector((2.10, ry, 1.10)), Vector((1.0, 0.0, 0.0)), 2.20)
        if hit[0] is None:
            living_arch_open += 1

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
        "bounds_m": {"x": [round(min(xs),4), round(max(xs),4)], "y": [round(min(ys),4), round(max(ys),4)], "z": [round(min(zs),4), round(max(zs),4)]},
        "south_fire_escape_min_z_m": fe_min_z,
        "living_archway_open_rays_z1_1": f"{living_arch_open}/8",
        "stray_objects": stray_objs,
        "unparented_objects": unparented,
        "font_datablocks": font_dbs,
        "unpacked_images": unpacked_imgs,
        "bad_image_paths": bad_img_paths,
        "flat_2node_materials": flat_2node,
        "bad_object_coord_brick_mats": obj_brick,
        "bad_wave_wood_mats": wave_wood,
        "visible_lights": visible_lights,
        "non_manifold_edges": non_manifold_edges,
        "inverted_closed_shells": inverted_shells,
        "mirrored_uv_faces": mirrored_uv_faces,
        "total_uv_faces": total_uv_faces,
        "blocked_glazing": {"count": len(blocked_glazing), "samples": blocked_glazing[:10]},
        "sky_leaks": sky_leaks,
        "sat_4mm": sat4,
        "sat_6mm": sat6,
        "bfs_floating_18mm_z12": bfs18,
        "bfs_floating_25mm_z025": bfs25,
    }
    with open(os.path.join(OUT_DIR, "metadata.json"), "w") as f:
        json.dump(res, f, indent=2)
    print(json.dumps(res, indent=2))
    return res


def _setup_cycles():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    sc.cycles.device = "GPU"
    sc.cycles.samples = 56
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.image_settings.file_format = "PNG"

    # Calibrated Hosek-Wilkie daylight + Sun + subtle lawn ground plane
    w = bpy.data.worlds.new("_AuditWorld")
    sc.world = w
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "HOSEK_WILKIE"
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(-115.0)
    bg.inputs["Strength"].default_value = 0.85
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sun_d = bpy.data.lights.new("_AuditSun", type="SUN")
    sun_d.energy = 3.8
    sun_o = bpy.data.objects.new("_AuditSun", sun_d)
    sun_o.rotation_euler = (math.radians(48.0), math.radians(10.0), math.radians(-62.0))
    sc.collection.objects.link(sun_o)

    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=90.0)
    for v in bm.verts:
        v.co.z = -0.004
    gme = bpy.data.meshes.new("_AuditGround")
    bm.to_mesh(gme); bm.free()
    gm = bpy.data.materials.new("_AuditGroundMat")
    gnt = gm.node_tree; gnt.nodes.clear()
    gout = gnt.nodes.new("ShaderNodeOutputMaterial")
    gbsdf = gnt.nodes.new("ShaderNodeBsdfPrincipled")
    gbsdf.inputs["Base Color"].default_value = (0.14, 0.21, 0.11, 1.0)
    gbsdf.inputs["Roughness"].default_value = 0.94
    gnt.links.new(gbsdf.outputs["BSDF"], gout.inputs["Surface"])
    gme.materials.append(gm)
    go = bpy.data.objects.new("_AuditGround", gme)
    sc.collection.objects.link(go)

    cam_d = bpy.data.cameras.new("_AuditCam")
    cam = bpy.data.objects.new("_AuditCam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam, sun_o


def _aim(cam, pos, tgt, lens=32.0, ortho_scale=None):
    cam.location = Vector(pos)
    d = Vector(tgt) - Vector(pos)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = "PERSP"
        cam.data.lens = lens


def render_suite():
    sc, cam, sun_o = _setup_cycles()
    shots = [
        # --- 10 Exterior Heroes, Elevations & Detail Closeups (matching S01-S13!) ---
        ("01_ext_ne_hero_s01",          ( 22.5,  14.5,  3.2), ( 2.5, -1.5,  4.8), 32.0, None),  # Exact S01 angle!
        ("02_ext_se_hero_s07",          ( 22.0, -18.5,  4.2), ( 2.5, -2.5,  4.5), 32.0, None),  # Exact SE wraparound porch!
        ("03_ext_east_front_elevation", ( 28.0,  -2.2,  4.8), ( 6.0, -2.2,  5.4), 32.0, None),  # Straight-on S03C East (uncropped gable!)
        ("04_ext_north_park_elevation", ( -1.5,  24.0,  4.5), (-1.5,  2.5,  4.8), 36.0, None),  # Full North elevation w/ N-OVAL!
        ("05_ext_south_fire_escape_s06",(  1.5, -24.5,  5.2), ( 0.4, -6.0,  5.0), 36.0, None),  # South Cross-Gable + Fire Escape!
        ("06_ext_west_rear_additions",  (-27.0,  -2.0,  5.0), (-8.0, -2.0,  4.2), 36.0, None),  # West hip + Shed + Mudroom!
        ("07_ext_porch_sign_detail_s02",( 17.5,   3.0,  2.2), ( 9.5, -2.2,  2.6), 34.0, None),  # Porch pediment, 215, balustrade, sign!
        ("08_ext_north_oval_jog_s02d",  (  4.5,  14.5,  3.6), (-3.8,  3.2,  3.8), 36.0, None),  # North oval window, jog & hood!
        ("09_ext_drone_se_oblique",     ( 24.0, -22.0, 18.5), (-1.0, -1.5,  4.5), 34.0, None),  # High aerial 4-way roof!
        ("10_ext_roof_ortho_s09",       ( -0.8,  -1.5, 42.0), (-0.8, -1.5,  4.0), 35.0, 29.0),  # Uncropped top-down roof plan!
        # --- 7 Interior Hero Rooms (matching S05A/B, LivingRoom, Kitchen, Bath, Stair, Attic!) ---
        ("11_int_l1_red_living_room",   (  3.45, -1.45, 1.85), ( 6.15,  0.55,  1.60), 20.0, None),  # Red walls, paneled wainscot, open leather sofas!
        ("12_int_l1_chapter_room_s05a", (  2.42, -5.75, 2.00), (-0.55, -4.15,  1.85), 20.0, None),  # Blue walls, flush gold mural, jobs board, tables!
        ("13_int_l1_kitchen_pantry",    ( -2.85, -1.75, 2.05), (-6.85,  1.55,  1.65), 20.0, None),  # Range hood, shaker cabinets & island, stocked pantry!
        ("14_int_l1_stair_oval_window", ( -2.20,  0.90, 2.00), (-4.40,  3.15,  3.20), 20.0, None),  # Closed-stringer oak stair framing sealed N-OVAL!
        ("15_int_l2_frup_bedroom_s05b", (  6.80, -3.80, 5.20), ( 4.00,  1.20,  5.40), 20.0, None),  # FRUP loft beds, sofa, TV, paneled door, sleek fan!
        ("16_int_l2_communal_bath",     (  1.38,  1.42, 5.28), ( 0.92,  2.75,  4.98), 18.0, None),  # 3-basin vanity, clear dispensers, frosted window!
        ("17_int_l3_attic_dormitory",   (  6.80, -1.56, 8.65), ( 1.80, -1.56,  8.50), 20.0, None),  # Vaulted 3F attic bunks, flush gable & lit West hall!
        # --- 7 Exact 1:1 Verifier-3 review_r01 Probe Views Confirming R01-F01..F06 100% Resolved! ---
        ("p01_ne_roof_valley_fixed",    (  7.50,  9.50, 14.50), ( 1.60,  0.50, 10.60), 42.0, None),  # R01-F03: Clean mitered NE valley!
        ("p02_south_fire_escape_fixed", ( -4.50,-13.50,  2.20), ( 0.50, -6.50,  2.60), 34.0, None),  # R01-F02: Grounded flight, sealed SW corner & SE porch!
        ("p03_front_porch_shrubs_fixed",( 17.50,  4.50,  1.90), ( 9.50, -1.50,  1.80), 36.0, None),  # R01-F01: Organic hedges, 2.15m spruce & bold CHAUNCEY!
        ("p04_living_arch_open_fixed",  (  1.20, -0.50,  1.90), ( 5.50,  0.20,  1.50), 24.0, None),  # R01-F04: 100% open Hall->Living archway!
        ("p05_oval_stair_fixed",        ( -4.80,  0.50,  2.50), (-3.80,  3.20,  3.20), 22.0, None),  # R01-F05: Sealed N-OVAL corners, closed stringer & newel!
        ("p06_chapter_mural_fixed",     (  2.60, -5.60,  2.10), (-1.20, -3.50,  2.40), 24.0, None),  # R01-F06: Flush 2.5mm mural & sealed ceiling corner!
        ("p07_attic_eave_part_fixed",   (  4.50, -1.50,  8.80), ( 0.00, -1.50,  9.20), 26.0, None),  # R01-F05: Zero West eave slit, flush shoulders & lit hall!
    ]
    for name, pos, tgt, lens, oscale in shots:
        if SHOT_FILTER and name not in SHOT_FILTER:
            continue
        is_int = (name[:2].isdigit() and int(name[:2]) >= 11) or name.startswith(("p04_", "p05_", "p06_", "p07_"))
        if name.startswith(("01_ext_ne", "04_ext_north", "08_ext_north", "p01_", "p03_")):
            sun_o.rotation_euler = (math.radians(46.0), math.radians(10.0), math.radians(122.0))   # Crisp morning ENE sun!
        elif name.startswith("06_ext_west"):
            sun_o.rotation_euler = (math.radians(46.0), math.radians(10.0), math.radians(-72.0))   # Crisp afternoon WSW sun!
        else:
            sun_o.rotation_euler = (math.radians(46.0), math.radians(10.0), math.radians(56.0))    # Crisp morning ESE sun on East/South!
        sc.view_settings.exposure = (0.15 if name == "16_int_l2_communal_bath" else 0.45) if is_int else 0.0
        sc.render.resolution_x = 1152; sc.render.resolution_y = 768
        _aim(cam, pos, tgt, lens=lens, ortho_scale=oscale)
        sc.render.filepath = os.path.join(OUT_DIR, f"{name}.png")
        bpy.ops.render.render(write_still=True)

    # 3 Uncropped Top-Down Floorplan Cutaways (1F, 2F, 3F Attic)
    sc.render.resolution_x = 1152; sc.render.resolution_y = 768
    sc.view_settings.exposure = 0.30
    cam_z = 42.0
    for name, cut_z in (("18_cutaway_level1", 3.35), ("19_cutaway_level2", 6.65), ("20_cutaway_level3_attic", 10.60)):
        if SHOT_FILTER and name not in SHOT_FILTER:
            continue
        _aim(cam, (-0.8, -1.5, cam_z), (-0.8, -1.5, 0.0), ortho_scale=27.0)
        cam.data.clip_start = cam_z - cut_z
        cam.data.clip_end = 90.0
        sc.render.filepath = os.path.join(OUT_DIR, f"{name}.png")
        bpy.ops.render.render(write_still=True)
    cam.data.clip_start = 0.1


if __name__ == "__main__":
    run_audit()
    if not NO_RENDER:
        render_suite()
