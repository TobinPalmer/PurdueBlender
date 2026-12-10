"""
R154 Drew & Brittany Brees Student-Athlete Academic Center + Holloway Gymnasium (BRES) — revision_r01
Exact Verifier-Parity Fresh-Open Technical Audit (TRUE AABB-sweep 2D-clipped SAT 4/6mm,
symmetric BFS floating 18/25mm, centroid-referenced inverted closed shells, non-manifold edges,
mirrored UVs, blocked glazing, direct sky leaks, portable packed_files paths & shader checks)
+ 22-View Cycles METAL GPU Render Suite.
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
BUILDING_ID = "brees_student_athletic_academic_center"
BLEND_PATH = BASE / "modular" / "buildings" / f"{BUILDING_ID}.blend"
OUT_DIR = BASE / "audit" / BUILDING_ID / "second_pass" / "revision_r02"
EXT_DIR = OUT_DIR / "renders_exterior"
INT_DIR = OUT_DIR / "renders_interior"
PROBE_DIR = OUT_DIR / "renders_probes"
EXT_DIR.mkdir(parents=True, exist_ok=True)
INT_DIR.mkdir(parents=True, exist_ok=True)
PROBE_DIR.mkdir(parents=True, exist_ok=True)

THETA = math.radians(2.735)
CT, ST = math.cos(THETA), math.sin(THETA)


def uvw(u, v, z):
    return Vector((u * CT - v * ST, u * ST + v * CT, z))


def to_uv(w):
    return (w.x * CT + w.y * ST, -w.x * ST + w.y * CT, w.z)


argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
AUDIT_ONLY = "--audit-only" in argv
DUMP_SAT = "--dump-sat" in argv
DUMP_FLOAT = "--dump-float" in argv
FILTER_PREFIX = argv[argv.index("--filter") + 1] if "--filter" in argv else None


def tri_2d_overlap_area(t1, t2, normal):
    ax, ay, az = abs(normal.x), abs(normal.y), abs(normal.z)
    if az >= ax and az >= ay:
        proj = lambda p: (p.x, p.y)
    elif ax >= ay:
        proj = lambda p: (p.y, p.z)
    else:
        proj = lambda p: (p.x, p.z)
    p1 = [proj(p) for p in t1]
    p2 = [proj(p) for p in t2]

    def signed_area(poly):
        a = 0.0
        for i in range(len(poly)):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % len(poly)]
            a += x1 * y2 - x2 * y1
        return 0.5 * a

    if signed_area(p1) < 0:
        p1.reverse()
    if signed_area(p2) < 0:
        p2.reverse()
    out = p1
    for i in range(len(p2)):
        if not out:
            return 0.0
        ax_, ay_ = p2[i]
        bx_, by_ = p2[(i + 1) % len(p2)]
        ex, ey = bx_ - ax_, by_ - ay_
        inp = out
        out = []
        s = inp[-1]
        s_in = (ex * (s[1] - ay_) - ey * (s[0] - ax_)) >= -1e-9
        for e in inp:
            e_in = (ex * (e[1] - ay_) - ey * (e[0] - ax_)) >= -1e-9
            if e_in:
                if not s_in:
                    dx, dy = e[0] - s[0], e[1] - s[1]
                    den = ex * dy - ey * dx
                    if abs(den) > 1e-12:
                        t = (ex * (ay_ - s[1]) - ey * (ax_ - s[0])) / den
                        out.append((s[0] + t * dx, s[1] + t * dy))
                out.append(e)
            elif s_in:
                dx, dy = e[0] - s[0], e[1] - s[1]
                den = ex * dy - ey * dx
                if abs(den) > 1e-12:
                    t = (ex * (ay_ - s[1]) - ey * (ax_ - s[0])) / den
                    out.append((s[0] + t * dx, s[1] + t * dy))
            s, s_in = e, e_in
    if len(out) < 3:
        return 0.0
    return abs(signed_area(out)) / max(ax, ay, az, 1e-9)


def run_audit():
    sha256 = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
    fsize = BLEND_PATH.stat().st_size
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))

    scene = bpy.context.scene
    top_colls = list(scene.collection.children)
    target_coll = bpy.data.collections.get(f"Asset_{BUILDING_ID}")
    root_obj = bpy.data.objects.get(f"AssetRoot_{BUILDING_ID}") or bpy.data.objects.get("AssetRoot")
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
    ext_libs = [l.filepath for l in bpy.data.libraries]
    visible_lights = [l.name for l in lights if l.visible_camera]
    massing_hits = [
        x for x in (
            [s.name for s in bpy.data.scenes]
            + [c.name for c in bpy.data.collections]
            + [o.name for o in bpy.data.objects]
            + [m.name for m in bpy.data.materials]
            + [str(v) for v in (target_coll.values() if target_coll else [])]
        ) if "massing" in x.lower()
    ]

    packed_imgs, unpacked_imgs, bad_img_paths = [], [], []
    for img in bpy.data.images:
        if img.name == "Render Result" or img.source == "VIEWER":
            continue
        fp = img.filepath or ""
        pfs = [pf.filepath for pf in img.packed_files]
        if img.packed_file is not None:
            packed_imgs.append(img.name)
        else:
            unpacked_imgs.append(img.name)
        for p in [fp] + pfs:
            if not p or not p.startswith("//textures/") or "/tmp" in p or "/Users" in p:
                bad_img_paths.append({"name": img.name, "path": p})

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
            if n.type == "TEX_WAVE" and any(k in mat.name.lower() for k in ("wood", "oak", "walnut", "maple", "mahogany")):
                wave_wood.append(mat.name)

    min_v = Vector((1e9, 1e9, 1e9))
    max_v = Vector((-1e9, -1e9, -1e9))
    all_tris = []
    closed_total = 0
    inverted_count = 0
    non_manifold_edges = 0
    mirrored_uvs = 0
    islands = []
    full_verts, full_polys = [], []
    glaz_tris = []

    for oi, o in enumerate(meshes):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        uv_lay = bm.loops.layers.uv.active
        mats = [s.material.name if s.material else "NONE" for s in o.material_slots]
        for v in bm.verts:
            p = v.co
            min_v.x = min(min_v.x, p.x); min_v.y = min(min_v.y, p.y); min_v.z = min(min_v.z, p.z)
            max_v.x = max(max_v.x, p.x); max_v.y = max(max_v.y, p.y); max_v.z = max(max_v.z, p.z)
        v_off = len(full_verts)
        full_verts.extend(v.co.copy() for v in bm.verts)
        for f in bm.faces:
            mname = mats[f.material_index] if f.material_index < len(mats) else "NONE"
            fvs = [v_off + v.index for v in f.verts]
            for k in range(1, len(fvs) - 1):
                full_polys.append((fvs[0], fvs[k], fvs[k + 1]))
            # Check mirrored UVs on signage/artwork/court/flag/scoreboard materials
            if uv_lay and any(tag in mname for tag in ("Banner", "Mural", "Screen", "Monitor", "Banners", "BelinCourt", "MotionP", "Flag", "Scoreboard")):
                uvs = [l[uv_lay].uv for l in f.loops]
                area_uv = sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y - uvs[(i + 1) % len(uvs)].x * uvs[i].y for i in range(len(uvs)))
                if area_uv < -1e-6:
                    mirrored_uvs += 1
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
            all_tris.append((oi, o.name, mname, n, d, (v0, v1, v2), bb, f.index))
            if o.name == "BRES_Exterior_Glazing_Doors" and "Glass" in mname:
                glaz_tris.append(((v0 + v1 + v2) / 3.0, n))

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
            vmap = {cv.index: idx for idx, cv in enumerate(comp_v)}
            pts = [cv.co.copy() for cv in comp_v]
            p_idx = [(vmap[f.verts[0].index], vmap[f.verts[k].index], vmap[f.verts[k + 1].index]) for f in comp_f for k in range(1, len(f.verts) - 1)]
            mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            f0 = next(iter(comp_f))
            im = mats[f0.material_index] if f0.material_index < len(mats) else "NONE"
            islands.append({"obj": o.name, "mat": im, "pts": pts, "bvh": BVHTree.FromPolygons(pts, p_idx), "mn": mn, "mx": mx, "z_min": mn.z})
        bm.free()

    # Blind-spot-free TRUE AABB-sweep exact 2D-clipped same-facing SAT at 4mm & 6mm (dot >= 0.994, >= 0.1 cm^2, incl. same_obj_same_shell!)
    def run_sat(tol_mm):
        tol = tol_mm / 1000.0
        # 2-axis overlapping normal buckets (step=0.125 > sin(acos(0.994))=0.109 -> ZERO normal-quantization blind spots!)
        step_n = 0.125
        buckets = defaultdict(list)
        for idx, t in enumerate(all_tris):
            n = t[3]
            kx = int(math.floor(n.x / step_n))
            ky = int(math.floor(n.y / step_n))
            kz = int(math.floor(n.z / step_n))
            db = int(math.floor(t[4] / (tol * 2.0)))
            for dx in (0, 1):
                for dy in (0, 1):
                    for dz in (0, 1):
                        for dd in (0, 1):
                            buckets[(kx + dx, ky + dy, kz + dz, db + dd)].append(idx)
        seen = set()
        dm = co = so = 0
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
                    if bj[2] > bi[3] + tol or bi[2] > bj[3] + tol or bj[4] > bi[5] + tol or bi[4] > bj[5] + tol:
                        continue
                    # Skip two triangles from the exact same source polygon
                    if ti[0] == tj[0] and ti[7] == tj[7]:
                        continue
                    pair = (i, j) if i < j else (j, i)
                    if pair in seen:
                        continue
                    seen.add(pair)
                    if ti[3].dot(tj[3]) < 0.994:
                        continue
                    dist = abs(ti[4] - tj[4])
                    if dist > tol:
                        continue
                    if tri_2d_overlap_area(ti[5], tj[5], ti[3]) < 1e-5:
                        continue
                    if ti[2] != tj[2]:
                        dm += 1
                    elif ti[0] != tj[0]:
                        co += 1
                    else:
                        so += 1
                    gk = f"{ti[1]}:{ti[2]} <-> {tj[1]}:{tj[2]}"
                    grouped[gk] += 1
                    if DUMP_SAT and tol_mm == 6.0 and grouped[gk] <= 4:
                        u1, v1, z1 = to_uv((ti[5][0] + ti[5][1] + ti[5][2]) / 3.0)
                        u2, v2, z2 = to_uv((tj[5][0] + tj[5][1] + tj[5][2]) / 3.0)
                        print(f"SAT6 | {gk} | f=({ti[7]},{tj[7]}) uv1=({u1:.3f},{v1:.3f},{z1:.3f}) uv2=({u2:.3f},{v2:.3f},{z2:.3f}) d={dist*1000:.1f}mm")
                    if gk not in ex_loc:
                        u1, v1, z1 = to_uv(ti[5][0])
                        ex_loc[gk] = [round(u1, 2), round(v1, 2), round(z1, 2), round(dist * 1000, 1)]
        return {"diff_mat": dm, "cross_obj": co, "same_obj": so, "total": dm + co + so,
                "top": [{"pair": k, "count": c, "uvz_d": ex_loc[k]} for k, c in grouped.most_common(12)]}

    sat_4 = run_sat(4.0)
    sat_6 = run_sat(6.0)

    # Symmetric Component-Graph BFS floating at 18mm & 25mm (ground_z = 0.12m)
    def run_floating_bfs(tol_mm, ground_z=0.12):
        tol = tol_mm / 1000.0
        n_isl = len(islands)
        grounded = [isl["z_min"] <= ground_z for isl in islands]
        q = deque([i for i, g in enumerate(grounded) if g])
        while q:
            i = q.popleft()
            a = islands[i]
            for j in range(n_isl):
                if grounded[j]:
                    continue
                b = islands[j]
                if a["mx"].x + tol < b["mn"].x or b["mx"].x + tol < a["mn"].x or a["mx"].y + tol < b["mn"].y or b["mx"].y + tol < a["mn"].y or a["mx"].z + tol < b["mn"].z or b["mx"].z + tol < a["mn"].z:
                    continue
                hit = any(b["bvh"].find_nearest(p, tol)[0] is not None for p in a["pts"]) or any(a["bvh"].find_nearest(p, tol)[0] is not None for p in b["pts"])
                if hit:
                    grounded[j] = True
                    q.append(j)
        fl = [islands[i] for i in range(n_isl) if not grounded[i]]
        by_grp = Counter((isl["obj"], isl["mat"]) for isl in fl)
        samples = []
        seen_g = set()
        for isl in fl:
            gk = (isl["obj"], isl["mat"])
            if gk in seen_g:
                continue
            seen_g.add(gk)
            u, v, z = to_uv((isl["mn"] + isl["mx"]) * 0.5)
            samples.append({"obj": isl["obj"], "mat": isl["mat"], "count": by_grp[gk], "z_min": round(isl["z_min"], 3), "uvz": [round(u, 2), round(v, 2), round(z, 2)]})
        if DUMP_FLOAT and tol_mm == 18.0:
            for s in sorted(samples, key=lambda x: -x["count"]):
                print("FLOAT18 |", s)
        return len(fl), sorted(samples, key=lambda x: -x["count"])[:20]

    fl_18, fl_18_samples = run_floating_bfs(18.0)
    fl_25, _ = run_floating_bfs(25.0)

    # Full-scene BVH for blocked exterior glazing & direct sky leaks
    opaque_verts, opaque_polys = [], []
    for o in meshes:
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        mats = [s.material.name if s.material else "NONE" for s in o.material_slots]
        vo = len(opaque_verts)
        opaque_verts.extend(v.co.copy() for v in bm.verts)
        for f in bm.faces:
            mn = mats[f.material_index] if f.material_index < len(mats) else "NONE"
            if "Glass" in mn:
                continue
            fvs = [vo + v.index for v in f.verts]
            for k in range(1, len(fvs) - 1):
                opaque_polys.append((fvs[0], fvs[k], fvs[k + 1]))
        bm.free()
    opaque_bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)

    blocked_glaz = 0
    for c_pt, n_g in glaz_tris:
        h1 = opaque_bvh.ray_cast(c_pt + n_g * 0.03, n_g, 0.22)[0] is not None
        h2 = opaque_bvh.ray_cast(c_pt - n_g * 0.03, -n_g, 0.22)[0] is not None
        if h1 and h2:
            blocked_glaz += 1

    # Direct sky leaks across 14 interior room probes (straight up +Z ray must hit ceiling/roof!)
    sky_probes = [
        (-7.5, +15.0, 1.5), (-17.0, +20.0, 1.5), (-25.5, +21.0, 1.5), (-26.0, +10.0, 1.5),
        (-17.8, +7.0, 1.5), (-19.7, +12.3, 1.5), (-16.0, +12.3, 1.5), (-12.0, -1.0, 1.5),
        (-25.4, -4.5, 1.5), (-7.3, +33.8, 1.5), (-18.6, +21.8, 5.8), (-12.5, +6.0, 5.8),
        (-28.2, -4.8, 5.8), (+16.5, +5.7, 2.0),
    ]
    sky_leaks = sum(1 for (u, v, z) in sky_probes if opaque_bvh.ray_cast(uvw(u, v, z), Vector((0, 0, 1)), 40.0)[0] is None)

    report = {
        "sha256": sha256,
        "size_bytes": fsize,
        "sole_coll_ok": sole_coll_ok,
        "massing_hits": len(massing_hits),
        "stray": len(stray),
        "unparented": len(unparented),
        "cameras": len(cameras),
        "fonts": len(fonts),
        "curves": len(curves),
        "ext_libs": len(ext_libs),
        "visible_lights": len(visible_lights),
        "bounds_xyz": [[round(min_v.x, 4), round(max_v.x, 4)], [round(min_v.y, 4), round(max_v.y, 4)], [round(min_v.z, 4), round(max_v.z, 4)]],
        "packed_imgs": len(packed_imgs),
        "unpacked_imgs": len(unpacked_imgs),
        "bad_img_paths": len(bad_img_paths),
        "flat_2node": len(flat_2node),
        "brick_obj_coord": len(brick_obj_coord),
        "wave_wood": len(wave_wood),
        "sat_4mm": {k: sat_4[k] for k in ("diff_mat", "cross_obj", "same_obj", "total")},
        "sat_6mm": {k: sat_6[k] for k in ("diff_mat", "cross_obj", "same_obj", "total")},
        "sat_6mm_top": sat_6["top"],
        "closed_shells": closed_total,
        "inverted": inverted_count,
        "non_manifold": non_manifold_edges,
        "floating_18mm": fl_18,
        "floating_18_samples": fl_18_samples,
        "floating_25mm": fl_25,
        "mirrored_uvs": mirrored_uvs,
        "blocked_glazing": blocked_glaz,
        "sky_leaks": sky_leaks,
    }
    print("=== R154 BRES revision_r02 VERIFIER-EXACT AUDIT ===")
    print(json.dumps(report, indent=2))
    (OUT_DIR / "audit_report.json").write_text(json.dumps(report, indent=2))
    return report


if AUDIT_ONLY:
    run_audit()
    sys.exit(0)

# =============================================================================
# CYCLES METAL GPU 22-VIEW RENDER SUITE (8 EXTERIOR + 12 INTERIOR + 2 CUTAWAYS!)
# =============================================================================
bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "GPU"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "METAL"
prefs.get_devices()
for d in prefs.devices:
    d.use = (d.type == "METAL")
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.cycles.diffuse_bounces = 3
scene.cycles.glossy_bounces = 2
scene.cycles.transmission_bounces = 4
scene.cycles.transparent_max_bounces = 6
scene.render.resolution_x = 1280
scene.render.resolution_y = 854
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"

# Physical sky calibrated for Blender 5.3 MULTIPLE_SCATTERING (Strength=0.14 -> crisp museum contrast!)
w = bpy.data.worlds.new("BRES_World")
scene.world = w
w.use_nodes = True
nt = w.node_tree
nt.nodes.clear()
wo = nt.nodes.new("ShaderNodeOutputWorld")
bg = nt.nodes.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 0.14
sky = nt.nodes.new("ShaderNodeTexSky")
sky.sky_type = "MULTIPLE_SCATTERING"
sky.sun_disc = True
sky.sun_elevation = math.radians(34.0)
sky.sun_rotation = math.radians(235.0)
sky.air_density = 1.2
nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], wo.inputs["Surface"])

bpy.ops.mesh.primitive_plane_add(size=450.0, location=(0.0, 0.0, -0.015))
gnd = bpy.context.active_object
gm = bpy.data.materials.new("_TmpGround")
gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.24, 0.30, 0.17, 1.0)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
gnd.data.materials.append(gm)

cam_data = bpy.data.cameras.new("_TmpCam")
cam_obj = bpy.data.objects.new("_TmpCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj


def render_shot(out_path, eye_uvz, tgt_uvz, lens=28.0, ortho_scale=None, exposure=0.0, samples=48, hide_objs=None, sun_rot=235.0, sun_elev=34.0, clip_start=0.05):
    if FILTER_PREFIX and not any(out_path.name.startswith(p) for p in FILTER_PREFIX.split(",")):
        return
    sky.sun_rotation = math.radians(sun_rot)
    sky.sun_elevation = math.radians(sun_elev)
    hidden = []
    for hn in (hide_objs or []):
        o = bpy.data.objects.get(hn)
        if o:
            o.hide_render = True
            hidden.append(o)
    cam_obj.location = uvw(*eye_uvz)
    tgt_w = uvw(*tgt_uvz)
    d = tgt_w - cam_obj.location
    if ortho_scale is not None and abs(d.x) < 1e-4 and abs(d.y) < 1e-4:
        cam_obj.rotation_euler = (0.0, 0.0, THETA)
    else:
        cam_obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.type = "PERSP"
        cam_data.lens = lens
    cam_data.clip_start = clip_start
    cam_data.clip_end = 450.0
    scene.view_settings.exposure = exposure
    scene.cycles.samples = samples
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    for o in hidden:
        o.hide_render = False
    print(f"[RENDER] {out_path.name}")


# --- 8 EXTERIOR RENDERS (MATCHING S01, S02, S03, S06A-C!) ---
render_shot(EXT_DIR / "ext_01_west_brees_sign_banner_ivy.png", (-52.0, -4.5, 4.0), (-31.9, +6.5, 6.4), lens=32.0, exposure=-0.25, samples=56, sun_rot=250.0)
render_shot(EXT_DIR / "ext_02_west_fascia_windows_close.png", (-43.5, -5.0, 3.8), (-31.9, -2.5, 5.8), lens=38.0, exposure=-0.25, samples=56, sun_rot=245.0)
render_shot(EXT_DIR / "ext_03_nw_oblique_aerial.png", (-78.0, +76.0, 34.0), (0.0, +4.0, 7.5), lens=30.0, exposure=-0.25, samples=48, sun_rot=225.0)
render_shot(EXT_DIR / "ext_04_sw_oblique_aerial.png", (-74.0, -72.0, 26.0), (-4.0, -6.0, 6.5), lens=28.0, exposure=-0.25, samples=48, sun_rot=230.0)
render_shot(EXT_DIR / "ext_05_north_barrel_canopy.png", (-24.0, +62.0, 3.2), (-5.0, +33.0, 4.8), lens=28.0, exposure=-0.25, samples=48, sun_rot=320.0)
render_shot(EXT_DIR / "ext_06_se_weist_fan_entrance.png", (+58.0, -46.0, 3.8), (+28.0, -14.0, 6.2), lens=28.0, exposure=-0.25, samples=48, sun_rot=145.0)
render_shot(EXT_DIR / "ext_07_south_concourse_apron.png", (-24.0, -64.0, 3.2), (-18.0, -30.0, 4.2), lens=28.0, exposure=-0.25, samples=48, sun_rot=195.0)
render_shot(EXT_DIR / "ext_08_top_ortho_roof.png", (0.0, +2.0, 110.0), (0.0, +2.0, 0.0), ortho_scale=96.0, exposure=-0.30, samples=48, sun_rot=200.0)

# --- 12 INTERIOR HERO RENDERS + 2 FULL-FLOOR CUTAWAYS ---
render_shot(INT_DIR / "int_01_holloway_belin_court_hero.png", (+32.0, -10.5, 4.4), (+14.0, +10.0, 2.4), lens=21.0, exposure=0.25, samples=56)
render_shot(INT_DIR / "int_02_holloway_north_scoreboard_trusses.png", (+8.0, -9.5, 3.8), (+18.0, +22.0, 6.5), lens=21.0, exposure=0.25, samples=56)
render_shot(INT_DIR / "int_03_1f_vanguard_curved_sofa_hero.png", (-6.2, +7.5, 1.75), (-8.8, +21.0, 1.35), lens=20.0, exposure=0.20, samples=56)
render_shot(INT_DIR / "int_04_1f_open_study_gold_wall.png", (-13.5, +17.5, 1.75), (-21.0, +21.5, 1.45), lens=20.0, exposure=0.20, samples=56)
render_shot(INT_DIR / "int_05_1f_group_study_corridor.png", (-22.5, +5.2, 1.70), (-22.5, +15.8, 1.45), lens=21.0, exposure=0.20, samples=56)
render_shot(INT_DIR / "int_06_1f_group_study_room.png", (-14.8, +5.2, 1.65), (-17.2, +9.4, 1.30), lens=20.0, exposure=0.20, samples=56)
render_shot(INT_DIR / "int_07_1f_dividable_classroom.png", (-19.8, -3.5, 1.75), (-8.5, +1.5, 1.35), lens=20.0, exposure=0.20, samples=56)
render_shot(INT_DIR / "int_08_1f_restroom_tiled.png", (-15.5, +14.2, 1.65), (-16.8, +10.4, 1.25), lens=18.0, exposure=0.20, samples=48)
render_shot(INT_DIR / "int_09_1f_newell_training_room.png", (-28.4, -8.5, 1.75), (-23.2, +0.5, 1.25), lens=20.0, exposure=0.20, samples=48)
render_shot(INT_DIR / "int_10_2f_drew_brees_lounge_hero.png", (-14.5, +18.0, 6.20), (-20.8, +25.5, 5.75), lens=20.0, exposure=0.20, samples=56)
render_shot(INT_DIR / "int_11_2f_ribnek_computer_lab.png", (-20.5, -3.2, 6.25), (-7.0, +11.0, 5.65), lens=20.0, exposure=0.20, samples=56)
render_shot(INT_DIR / "int_12_nw_fire_stairwell.png", (-25.0, +28.2, 1.90), (-30.5, +29.8, 2.80), lens=18.0, exposure=0.25, samples=48)

render_shot(
    INT_DIR / "int_cut_01_floor1_full_complex.png", (0.0, +1.0, 96.0), (0.0, +1.0, 0.5),
    ortho_scale=88.0, exposure=0.35, samples=40, clip_start=93.30,
    hide_objs=["BRES_Exterior_Bronze_Fascia_Roofs", "BRES_Interior_2F_Partitions_Furnishings"],
)
render_shot(
    INT_DIR / "int_cut_02_floor2_brees_center.png", (-18.0, +5.0, 96.0), (-18.0, +5.0, 5.0),
    ortho_scale=58.0, exposure=0.35, samples=40, clip_start=88.90,
    hide_objs=["BRES_Exterior_Bronze_Fascia_Roofs"],
)

# --- 7 EXACT 1:1 REVIEW_R01 VERIFICATION PROBES (R01-F01..R01-F08!) ---
render_shot(PROBE_DIR / "p01_west_sign_ivy_bronze_fixed.png", (-43.0, +3.2, 5.8), (-32.0, +4.2, 6.4), lens=35.0, exposure=-0.25, samples=48, sun_rot=250.0)
render_shot(PROBE_DIR / "p02_nw_stair_guardrail_fixed.png", (-46.5, +35.0, 7.8), (-35.5, +27.0, 3.2), lens=32.0, exposure=-0.25, samples=48, sun_rot=235.0)
render_shot(PROBE_DIR / "p03_se_holloway_parapet_sign_fixed.png", (+42.0, -40.0, 5.8), (+24.0, -20.5, 4.2), lens=30.0, exposure=-0.25, samples=48, sun_rot=155.0)
render_shot(PROBE_DIR / "p04_holloway_benches_banners_fixed.png", (+1.5, -10.0, 5.2), (+14.0, +7.5, 1.5), lens=22.0, exposure=0.25, samples=48)
render_shot(PROBE_DIR / "p05_1f_south_conf_and_partition_fixed.png", (-20.2, -11.4, 1.65), (-14.0, -3.0, 1.40), lens=20.0, exposure=0.20, samples=48)
render_shot(PROBE_DIR / "p06_1f_newell_exam_and_plunge_fixed.png", (-27.8, -11.8, 1.65), (-25.2, +0.2, 1.10), lens=20.0, exposure=0.20, samples=48)
render_shot(PROBE_DIR / "p07_1f_south_concourse_lit_doors_fixed.png", (-30.5, -22.4, 1.70), (+5.0, -22.4, 1.50), lens=20.0, exposure=0.20, samples=48)
print("[DONE] R154 BRES revision_r02 renders complete!")
