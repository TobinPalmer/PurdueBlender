#!/usr/bin/env python3
"""Verifier-parity technical audit & Cycles Metal GPU render suite for R132 Purdue Drug Discovery (revision_r01)."""
import bpy
import bmesh
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[4]
BUILDING_ID = "massing_purdue_drug_discovery_facility_fc72a4a"
ASSET_PATH = ROOT / "modular" / "buildings" / f"{BUILDING_ID}.blend"
OUT_DIR = Path(__file__).resolve().parent
RENDERS_DIR = OUT_DIR / "renders"
RENDERS_DIR.mkdir(parents=True, exist_ok=True)

THETA = math.radians(1.3916923482822878)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uv_pt(u, v, z=0.0):
    return Vector((u * COS_T + v * SIN_T, -u * SIN_T + v * COS_T, z))


# ---------------------------------------------------------------------------
# 1. CONTRACT, MATERIALS, LIGHTS & PACKED IMAGES CHECK
# ---------------------------------------------------------------------------
def audit_contract():
    scene = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{BUILDING_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{BUILDING_ID}")
    unparented = [o.name for o in bpy.data.objects if o is not root and o.parent is not root]
    bad_lights = [
        o.name for o in bpy.data.objects
        if o.type == "LIGHT" and (o.visible_camera or o.visible_glossy or o.visible_transmission)
    ]
    used_mats = set()
    for o in bpy.data.objects:
        if o.type == "MESH":
            for m in o.data.materials:
                if m:
                    used_mats.add(m)
    flat_mats = []
    for m in used_mats:
        if not m.use_nodes or len(m.node_tree.nodes) <= 2:
            flat_mats.append(m.name)
    packed = sorted(im.name for im in bpy.data.images if im.packed_file is not None)
    unpacked = sorted(im.name for im in bpy.data.images if im.packed_file is None)
    bad_paths = sorted(im.name for im in bpy.data.images if im.filepath)
    return {
        "scene_ok": scene.name == f"Building_{BUILDING_ID}",
        "collection_ok": col is not None,
        "root_empty_ok": root is not None and root.type == "EMPTY" and root.location.length < 1e-6,
        "cameras": len(bpy.data.cameras),
        "fonts": len(bpy.data.fonts),
        "libraries": len(bpy.data.libraries),
        "unparented": unparented,
        "bad_lights": bad_lights,
        "total_materials": len(used_mats),
        "flat_materials": sorted(flat_mats),
        "packed_images": packed,
        "unpacked_images": unpacked,
        "bad_image_paths": bad_paths,
    }


# ---------------------------------------------------------------------------
# 2. STRICT VERIFIER-PARITY PLANE-BUCKETED BVH SAT (4mm & 6mm, dot>=0.994)
# ---------------------------------------------------------------------------
def _clip_poly_2d(poly, a, b):
    """Clip 2D convex polygon against half-plane to the left of edge a->b."""
    out = []
    if not poly:
        return out
    ex, ey = b[0] - a[0], b[1] - a[1]

    def cross(p):
        return ex * (p[1] - a[1]) - ey * (p[0] - a[0])

    prev = poly[-1]
    prev_d = cross(prev)
    for cur in poly:
        cur_d = cross(cur)
        if cur_d >= -1e-9:
            if prev_d < -1e-9:
                t = prev_d / (prev_d - cur_d)
                out.append((prev[0] + t * (cur[0] - prev[0]), prev[1] + t * (cur[1] - prev[1])))
            out.append(cur)
        elif prev_d >= -1e-9:
            t = prev_d / (prev_d - cur_d)
            out.append((prev[0] + t * (cur[0] - prev[0]), prev[1] + t * (cur[1] - prev[1])))
        prev, prev_d = cur, cur_d
    return out


def _tri_overlap_area_2d(t1, t2):
    # Ensure CCW winding for clipper
    def ensure_ccw(t):
        area2 = (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0])
        return t if area2 >= 0 else [t[0], t[2], t[1]]

    p1 = ensure_ccw(t1)
    p2 = ensure_ccw(t2)
    poly = p1
    for i in range(3):
        poly = _clip_poly_2d(poly, p2[i], p2[(i + 1) % 3])
        if len(poly) < 3:
            return 0.0
    area = 0.0
    for i in range(len(poly)):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % len(poly)]
        area += x0 * y1 - x1 * y0
    return abs(area) * 0.5


def run_sat_audit(mesh_objs):
    tris = []  # (obj_name, mat_name, n_unit, v0, v1, v2, centroid, bmin, bmax)
    for ob in mesh_objs:
        mw = ob.matrix_world
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        mats = [m.name if m else "NONE" for m in ob.data.materials]
        for f in bm.faces:
            vs = [mw @ v.co for v in f.verts]
            e1, e2 = vs[1] - vs[0], vs[2] - vs[0]
            cr = e1.cross(e2)
            L = cr.length
            if L < 1e-7:
                continue
            n = cr / L
            c = (vs[0] + vs[1] + vs[2]) / 3.0
            mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
            mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
            mname = mats[f.material_index] if f.material_index < len(mats) else "NONE"
            tris.append((ob.name, mname, n, vs[0], vs[1], vs[2], c, mn, mx))
        bm.free()

    # Spatial grid hash on 0.65 m cells + normal-direction bucketing
    CELL = 0.65
    pad = 0.007
    grid = defaultdict(list)
    for idx, t in enumerate(tris):
        mn, mx = t[7], t[8]
        ix0, ix1 = int(math.floor((mn.x - pad) / CELL)), int(math.floor((mx.x + pad) / CELL))
        iy0, iy1 = int(math.floor((mn.y - pad) / CELL)), int(math.floor((mx.y + pad) / CELL))
        iz0, iz1 = int(math.floor((mn.z - pad) / CELL)), int(math.floor((mx.z + pad) / CELL))
        for ix in range(ix0, ix1 + 1):
            for iy in range(iy0, iy1 + 1):
                for iz in range(iz0, iz1 + 1):
                    grid[(ix, iy, iz)].append(idx)

    seen_pairs = set()
    res = {
        "4mm": {"diff_mat": 0, "cross_obj_same_mat": 0, "same_obj_same_mat": 0, "opp": 0},
        "6mm": {"diff_mat": 0, "cross_obj_same_mat": 0, "same_obj_same_mat": 0, "opp": 0},
    }
    group_counts = Counter()
    samples = []
    seen_sample_keys = set()

    for bucket in grid.values():
        nb = len(bucket)
        if nb < 2:
            continue
        for a_i in range(nb):
            i = bucket[a_i]
            ti = tris[i]
            ni, mni, mxi = ti[2], ti[7], ti[8]
            for b_i in range(a_i + 1, nb):
                j = bucket[b_i]
                pair = (i, j) if i < j else (j, i)
                if pair in seen_pairs:
                    continue
                tj = tris[j]
                mnj, mxj = tj[7], tj[8]
                if (mni.x > mxj.x + pad or mnj.x > mxi.x + pad or
                    mni.y > mxj.y + pad or mnj.y > mxi.y + pad or
                    mni.z > mxj.z + pad or mnj.z > mxi.z + pad):
                    continue
                dp = ni.dot(tj[2])
                if abs(dp) < 0.994:
                    continue
                seen_pairs.add(pair)
                # Perpendicular plane distance
                dist = abs((tj[6] - ti[6]).dot(ni))
                if dist > 0.0062:
                    continue
                # Project both triangles onto plane basis (ex, ey)
                ref = Vector((1.0, 0.0, 0.0)) if abs(ni.x) < 0.85 else Vector((0.0, 1.0, 0.0))
                ex = ref.cross(ni).normalized()
                ey = ni.cross(ex).normalized()
                t1_2d = [((v - ti[6]).dot(ex), (v - ti[6]).dot(ey)) for v in (ti[3], ti[4], ti[5])]
                t2_2d = [((v - ti[6]).dot(ex), (v - ti[6]).dot(ey)) for v in (tj[3], tj[4], tj[5])]
                ov = _tri_overlap_area_2d(t1_2d, t2_2d)
                if ov < 1e-5:  # 0.1 cm^2
                    continue
                same_face = dp > 0.0
                if same_face:
                    if ti[1] != tj[1]:
                        cat = "diff_mat"
                    elif ti[0] != tj[0]:
                        cat = "cross_obj_same_mat"
                    else:
                        cat = "same_obj_same_mat"
                else:
                    cat = "opp"
                if dist <= 0.0040:
                    res["4mm"][cat] += 1
                res["6mm"][cat] += 1
                if same_face:
                    key = f"{cat}:{ti[0]}:{ti[1]} <-> {tj[0]}:{tj[1]}"
                    group_counts[key] += 1
                    if key not in seen_sample_keys and len(samples) < 30:
                        seen_sample_keys.add(key)
                        mid = 0.5 * (ti[6] + tj[6])
                        samples.append({
                            "key": key,
                            "dist_mm": round(dist * 1000.0, 2),
                            "ov_cm2": round(ov * 10000.0, 2),
                            "xyz": [round(mid.x, 3), round(mid.y, 3), round(mid.z, 3)],
                        })
    return {
        "triangles_tested": len(tris),
        "4mm": res["4mm"],
        "6mm": res["6mm"],
        "top_groups": group_counts.most_common(12),
        "samples": samples,
    }


# ---------------------------------------------------------------------------
# 3. CLOSED-SHELL WINDING + STRICT SURFACE-TO-SURFACE FLOATING (>18mm)
# ---------------------------------------------------------------------------
def audit_normals_and_floating(mesh_objs):
    closed_total = 0
    inverted_total = 0
    inverted_samples = []

    # Collect connected components across all meshes & build per-component BVHs for floating check
    comps = []  # (ob_name, mat_name, verts_world, tris_idx, bmin, bmax, min_z)
    for ob in mesh_objs:
        mw = ob.matrix_world
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        mats = [m.name if m else "NONE" for m in ob.data.materials]
        visited = set()
        for f in bm.faces:
            if f.index in visited:
                continue
            stack = [f]
            comp_f = []
            visited.add(f.index)
            while stack:
                cur = stack.pop()
                comp_f.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            # Check closed manifold winding relative to component centroid
            comp_e = {e for cf in comp_f for e in cf.edges}
            is_closed = all(len(e.link_faces) == 2 for e in comp_e) and len(comp_f) >= 4
            comp_v = list({v for cf in comp_f for v in cf.verts})
            v_world = {v.index: mw @ v.co for v in comp_v}
            ctr = sum(v_world.values(), Vector((0, 0, 0))) / max(1, len(v_world))
            if is_closed:
                closed_total += 1
                vol6 = 0.0
                for cf in comp_f:
                    vs = [v_world[v.index] - ctr for v in cf.verts]
                    for k in range(1, len(vs) - 1):
                        vol6 += vs[0].dot(vs[k].cross(vs[k + 1]))
                if vol6 < -1e-7:
                    inverted_total += 1
                    if len(inverted_samples) < 8:
                        inverted_samples.append({"obj": ob.name, "xyz": [round(ctr.x, 2), round(ctr.y, 2), round(ctr.z, 2)]})
            # Store component for floating check
            vlist = [v_world[v.index] for v in comp_v]
            idx_map = {v.index: k for k, v in enumerate(comp_v)}
            tlist = []
            for cf in comp_f:
                vis = [idx_map[v.index] for v in cf.verts]
                for k in range(1, len(vis) - 1):
                    tlist.append((vis[0], vis[k], vis[k + 1]))
            bmin = Vector((min(p.x for p in vlist), min(p.y for p in vlist), min(p.z for p in vlist)))
            bmax = Vector((max(p.x for p in vlist), max(p.y for p in vlist), max(p.z for p in vlist)))
            mname = mats[comp_f[0].material_index] if comp_f[0].material_index < len(mats) else "NONE"
            comps.append((ob.name, mname, vlist, tlist, bmin, bmax, bmin.z))
        bm.free()

    # Component-graph BFS grounding from Z <= 0.12 m (18 mm surface-to-surface tolerance!)
    n_c = len(comps)
    bvhs = [BVHTree.FromPolygons(c[2], c[3]) for c in comps]
    adj = defaultdict(set)
    CELL = 1.5
    grid = defaultdict(list)
    for i, c in enumerate(comps):
        bmin, bmax = c[4], c[5]
        for ix in range(int(math.floor((bmin.x - 0.03) / CELL)), int(math.floor((bmax.x + 0.03) / CELL)) + 1):
            for iy in range(int(math.floor((bmin.y - 0.03) / CELL)), int(math.floor((bmax.y + 0.03) / CELL)) + 1):
                for iz in range(int(math.floor((bmin.z - 0.03) / CELL)), int(math.floor((bmax.z + 0.03) / CELL)) + 1):
                    grid[(ix, iy, iz)].append(i)

    TOL = 0.0185
    checked = set()
    for bucket in grid.values():
        nb = len(bucket)
        for a in range(nb):
            i = bucket[a]
            mni, mxi = comps[i][4], comps[i][5]
            for b in range(a + 1, nb):
                j = bucket[b]
                pr = (i, j) if i < j else (j, i)
                if pr in checked:
                    continue
                mnj, mxj = comps[j][4], comps[j][5]
                if (mni.x > mxj.x + TOL or mnj.x > mxi.x + TOL or
                    mni.y > mxj.y + TOL or mnj.y > mxi.y + TOL or
                    mni.z > mxj.z + TOL or mnj.z > mxi.z + TOL):
                    continue
                checked.add(pr)
                # Fast overlap or vertex-to-surface <= 18 mm
                if bvhs[i].overlap(bvhs[j]):
                    adj[i].add(j); adj[j].add(i)
                    continue
                # Symmetric sample check
                hit = False
                for p in comps[i][2]:
                    _, _, _, d = bvhs[j].find_nearest(p, TOL)
                    if d is not None and d <= TOL:
                        hit = True; break
                if not hit:
                    for p in comps[j][2]:
                        _, _, _, d = bvhs[i].find_nearest(p, TOL)
                        if d is not None and d <= TOL:
                            hit = True; break
                if hit:
                    adj[i].add(j); adj[j].add(i)

    grounded = set()
    q = []
    for i, c in enumerate(comps):
        if c[6] <= 0.12:
            grounded.add(i)
            q.append(i)
    while q:
        cur = q.pop()
        for nxt in adj[cur]:
            if nxt not in grounded:
                grounded.add(nxt)
                q.append(nxt)

    floating_samples = []
    for i, c in enumerate(comps):
        if i not in grounded:
            ctr = 0.5 * (c[4] + c[5])
            floating_samples.append({
                "obj": c[0], "mat": c[1],
                "xyz": [round(ctr.x, 3), round(ctr.y, 3), round(ctr.z, 3)],
                "zmin": round(c[6], 3),
            })

    return {
        "closed_shells": closed_total,
        "inverted_count": inverted_total,
        "inverted_samples": inverted_samples,
        "total_components": n_c,
        "floating_gt_18mm": len(floating_samples),
        "floating_samples": floating_samples[:20],
    }


# ---------------------------------------------------------------------------
# 4. DIRECT UPWARD SKY-LEAK CHECK FROM EVERY INTERIOR LIGHT
# ---------------------------------------------------------------------------
def audit_sky_leaks(mesh_objs):
    all_v, all_f = [], []
    off = 0
    for ob in mesh_objs:
        mw = ob.matrix_world
        me = ob.data
        for v in me.vertices:
            all_v.append(mw @ v.co)
        for p in me.polygons:
            vis = [off + idx for idx in p.vertices]
            for k in range(1, len(vis) - 1):
                all_f.append((vis[0], vis[k], vis[k + 1]))
        off += len(me.vertices)
    bvh = BVHTree.FromPolygons(all_v, all_f)
    leaks = []
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            loc, _, _, _ = bvh.ray_cast(o.matrix_world.translation, Vector((0, 0, 1)), 40.0)
            if loc is None:
                leaks.append(o.name)
    return {"lights_checked": sum(1 for o in bpy.data.objects if o.type == "LIGHT"),
            "direct_sky_leaks": len(leaks), "leak_names": leaks}


# ---------------------------------------------------------------------------
# 5. CYCLES METAL GPU RENDER SUITE (21 VIEWS: 7 EXT + 11 INT + 3 CUTAWAYS)
# ---------------------------------------------------------------------------
def setup_cycles(scene, samples=32):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 6
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        scene.cycles.device = "GPU"
    except Exception:
        scene.cycles.device = "CPU"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 854
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"

    # Physical Nishita Sky World
    w = bpy.data.worlds.new("_Audit_Sky")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(55.0)
    bg.inputs["Strength"].default_value = 0.55
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = w

    # Temporary lawn & concrete plaza ground plane (never saved to .blend!)
    gm = bpy.data.materials.new("_Audit_Ground")
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.14, 0.24, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=220.0)
    for v in bm.verts:
        v.co.z = -0.02
    me = bpy.data.meshes.new("_Audit_GroundMesh")
    bm.to_mesh(me); bm.free()
    me.materials.append(gm)
    gob = bpy.data.objects.new("_Audit_GroundObj", me)
    scene.collection.objects.link(gob)
    return sky, bg


def render_view(scene, cam_obj, sky, bg, fname, loc, tgt, lens=28.0, ortho_scale=None,
                sky_rot=55.0, sun_el=34.0, bg_str=0.22, exposure=-0.30):
    cam_obj.location = Vector(loc)
    direction = Vector(tgt) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
    sky.sun_rotation = math.radians(sky_rot)
    sky.sun_elevation = math.radians(sun_el)
    bg.inputs["Strength"].default_value = bg_str
    scene.view_settings.exposure = exposure
    scene.render.filepath = str(RENDERS_DIR / fname)
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED: {fname}", flush=True)


def render_all_views(scene):
    sky, bg = setup_cycles(scene, samples=32)
    cam_data = bpy.data.cameras.new("_Audit_Cam")
    cam_data.clip_start = 0.08
    cam_data.clip_end = 500.0
    cam_obj = bpy.data.objects.new("_Audit_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # --- 7 EXTERIOR VIEWS (matching BSA P01, P02, P03, P05, P08, P09 & A01!) ---
    render_view(scene, cam_obj, sky, bg, "r01_ext_01_wnw_hero.png",
                (-54.0, 14.0, 4.5), (-6.0, -4.0, 8.2), lens=32.0, sky_rot=62.0, sun_el=32.0, bg_str=0.22, exposure=-0.35)
    render_view(scene, cam_obj, sky, bg, "r01_ext_02_sw_butterfly_hero.png",
                (-40.0, -44.0, 4.2), (-8.0, -14.0, 9.8), lens=28.0, sky_rot=35.0, sun_el=24.0, bg_str=0.24, exposure=-0.30)
    render_view(scene, cam_obj, sky, bg, "r01_ext_03_west_entry_closeup.png",
                (-35.0, -19.0, 2.2), (-16.5, -17.5, 6.2), lens=28.0, sky_rot=50.0, sun_el=30.0, bg_str=0.22, exposure=-0.30)
    render_view(scene, cam_obj, sky, bg, "r01_ext_04_south_clinic_dr.png",
                (8.0, -56.0, 6.0), (0.0, -22.0, 8.5), lens=30.0, sky_rot=15.0, sun_el=34.0, bg_str=0.22, exposure=-0.35)
    render_view(scene, cam_obj, sky, bg, "r01_ext_05_se_east_facade.png",
                (52.0, -34.0, 14.0), (14.0, -2.0, 7.5), lens=30.0, sky_rot=295.0, sun_el=34.0, bg_str=0.22, exposure=-0.35)
    render_view(scene, cam_obj, sky, bg, "r01_ext_06_ne_north_penthouse.png",
                (44.0, 52.0, 18.0), (2.0, 12.0, 9.0), lens=30.0, sky_rot=225.0, sun_el=34.0, bg_str=0.22, exposure=-0.35)
    render_view(scene, cam_obj, sky, bg, "r01_ext_07_aerial_nadir.png",
                (-1.0, -0.5, 78.0), (-1.0, -0.5, 0.0), ortho_scale=86.0, sky_rot=45.0, sun_el=48.0, bg_str=0.20, exposure=-0.35)

    # --- 11 INTERIOR VIEWS (covering EVERY hero & secondary space across F1, F2 & F3!) ---
    # 1. F1 Double-Height SW Commons Atrium looking North (P11 exact match!)
    render_view(scene, cam_obj, sky, bg, "r01_int_01_f1_commons_atrium.png",
                uv_pt(-17.4, -17.2, 1.65), uv_pt(-14.6, -5.5, 3.80), lens=20.0, sky_rot=55.0, exposure=0.05)
    # 2. F1 SW Main Entrance Lobby & Purdue Drug Discovery Sign + Reception Desk
    render_view(scene, cam_obj, sky, bg, "r01_int_02_f1_entry_reception.png",
                uv_pt(-15.5, -21.8, 1.65), uv_pt(-8.0, -20.4, 1.65), lens=22.0, sky_rot=45.0, exposure=0.05)
    # 3. F1 Main Conference / Seminar Room (P14 exact match!)
    render_view(scene, cam_obj, sky, bg, "r01_int_03_f1_main_conference.png",
                uv_pt(-9.6, -11.2, 1.65), uv_pt(-3.5, -14.4, 1.45), lens=22.0, sky_rot=55.0, exposure=0.05)
    # 4. F1 Central Open Wet Chemistry Lab — Island Benches, Hollow Sinks, Pegboards & Reagent Shelves (P13!)
    render_view(scene, cam_obj, sky, bg, "r01_int_04_f1_wet_lab_benches.png",
                uv_pt(-9.6, 5.2, 1.68), uv_pt(-4.8, 13.8, 1.35), lens=22.0, sky_rot=60.0, exposure=0.05)
    # 5. F1 Chemical Fume Hood Bay & Emergency Safety Shower (P12 & P15!)
    render_view(scene, cam_obj, sky, bg, "r01_int_05_f1_fume_hoods.png",
                uv_pt(-9.4, 10.5, 1.62), uv_pt(-5.2, 15.8, 1.45), lens=24.0, sky_rot=60.0, exposure=0.05)
    # 6. F1 West Perimeter PI Executive Office
    render_view(scene, cam_obj, sky, bg, "r01_int_06_f1_pi_office.png",
                uv_pt(-13.1, 1.8, 1.60), uv_pt(-15.6, 4.8, 1.15), lens=22.0, sky_rot=60.0, exposure=0.05)
    # 7. F1 Men's ADA Restroom (hollow recessed porcelain sink, mirror, stall, toilet & grab bars!)
    render_view(scene, cam_obj, sky, bg, "r01_int_07_f1_ada_restroom.png",
                uv_pt(4.55, -20.15, 1.58), uv_pt(2.55, -21.85, 1.05), lens=18.0, sky_rot=45.0, exposure=0.05)
    # 8. F1 SE Elevator Bank & South Corridor
    render_view(scene, cam_obj, sky, bg, "r01_int_08_f1_elevator_corridor.png",
                uv_pt(10.8, -19.2, 1.65), uv_pt(12.5, -16.2, 1.45), lens=22.0, sky_rot=45.0, exposure=0.05)
    # 9. South Precast Fire Stairwell (looking up lower concrete flight, mid-landing, vertical window slot & steel handrails!)
    render_view(scene, cam_obj, sky, bg, "r01_int_09_south_stairwell.png",
                uv_pt(-5.6, -24.2, 1.55), uv_pt(-4.2, -20.6, 2.30), lens=18.0, sky_rot=35.0, exposure=0.10)
    # 10. F2 SW Mezzanine Overlook & Open Wet Lab Gallery
    render_view(scene, cam_obj, sky, bg, "r01_int_10_f2_mezzanine_gallery.png",
                uv_pt(-13.4, -17.0, 6.65), uv_pt(-16.2, -7.2, 5.60), lens=22.0, sky_rot=55.0, exposure=0.05)
    # 11. F3 SE Executive Conference Room & Wet Lab Corridor
    render_view(scene, cam_obj, sky, bg, "r01_int_11_f3_se_conference.png",
                uv_pt(13.1, -18.4, 11.55), uv_pt(15.4, -21.6, 10.95), lens=22.0, sky_rot=35.0, exposure=0.05)

    # --- 3 UNCROPPED FULL-FLOOR PLAN CUTAWAYS (F1, F2, F3) ---
    roof_ob = bpy.data.objects.get("DRUG_Ext_Roof_Butterfly")
    if roof_ob:
        roof_ob.hide_render = True
    cut_targets = [bpy.data.objects[n] for n in [
        "DRUG_Ext_Masonry_Precast", "DRUG_Ext_Glazing_Mullions",
        "DRUG_Int_Structure_Slabs", "DRUG_Int_Stairs_Elevators",
        "DRUG_Int_F1_Commons_Conf", "DRUG_Int_F1_Labs_Offices",
        "DRUG_Int_F2_Interior", "DRUG_Int_F3_Interior",
    ] if n in bpy.data.objects]
    orig_meshes = {o.name: o.data for o in cut_targets}

    for fname, z_lo, z_hi in [
        ("r01_cut_01_floor1.png", -0.1, 2.75),
        ("r01_cut_02_floor2.png", 4.80, 7.65),
        ("r01_cut_03_floor3.png", 9.68, 12.60),
    ]:
        tmp_mes = []
        for o in cut_targets:
            bm = bmesh.new()
            bm.from_mesh(orig_meshes[o.name])
            mw = o.matrix_world
            del_f = [f for f in bm.faces if not (z_lo <= (mw @ f.calc_center_median()).z <= z_hi)]
            if del_f:
                bmesh.ops.delete(bm, geom=del_f, context="FACES")
            me = bpy.data.meshes.new(f"_tmp_{o.name}")
            bm.to_mesh(me); bm.free()
            for m in orig_meshes[o.name].materials:
                me.materials.append(m)
            o.data = me
            tmp_mes.append(me)
        render_view(scene, cam_obj, sky, bg, fname,
                    (0.0, -0.5, z_hi + 55.0), (0.0, -0.5, z_lo + 1.0),
                    ortho_scale=86.0, sky_rot=45.0, sun_el=68.0, bg_str=0.35, exposure=-0.25)
        for o in cut_targets:
            o.data = orig_meshes[o.name]
        for me in tmp_mes:
            bpy.data.meshes.remove(me)


def main():
    audit_only = "--audit-only" in sys.argv
    sha = hashlib.sha256(ASSET_PATH.read_bytes()).hexdigest()
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]

    contract = audit_contract()
    sat = run_sat_audit(meshes)
    nf = audit_normals_and_floating(meshes)
    sky_res = audit_sky_leaks(meshes)

    report = {
        "building_id": BUILDING_ID,
        "sha256": sha,
        "mesh_count": len(meshes),
        "total_verts": sum(len(o.data.vertices) for o in meshes),
        "total_polys": sum(len(o.data.polygons) for o in meshes),
        "light_count": sum(1 for o in bpy.data.objects if o.type == "LIGHT"),
        "contract": contract,
        "sat": sat,
        "normals_and_floating": nf,
        "sky_leaks": sky_res,
    }
    (OUT_DIR / "audit_report.json").write_text(json.dumps(report, indent=2))
    print("=== R132 TECHNICAL AUDIT SUMMARY ===")
    print("SHA256:", sha)
    print("CONTRACT:", json.dumps(contract))
    print("SAT 4mm:", sat["4mm"], "| SAT 6mm:", sat["6mm"])
    if sat["top_groups"]:
        print("SAT TOP GROUPS:")
        for k, v in sat["top_groups"]:
            print(f"  {v:4d}  {k}")
    print(f"CLOSED SHELLS: {nf['closed_shells']} | INVERTED: {nf['inverted_count']}")
    print(f"COMPONENTS: {nf['total_components']} | FLOATING >18mm: {nf['floating_gt_18mm']}")
    if nf["floating_samples"]:
        for fs in nf["floating_samples"][:8]:
            print("  FLOAT:", fs)
    print("SKY LEAKS:", sky_res)

    if not audit_only:
        render_all_views(bpy.context.scene)


if __name__ == "__main__":
    main()
