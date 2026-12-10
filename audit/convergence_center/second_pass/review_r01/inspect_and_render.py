#!/usr/bin/env python3
"""Independent Second-Pass Forensic Audit & Verification Probe Renderer
R208 Convergence Center for Innovation and Collaboration (convergence_center) — review_r01
"""
import hashlib
import json
import math
import sys
import time
from collections import defaultdict, deque
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
ASSET_PATH = REPO / "modular/buildings/convergence_center.blend"
EXPECTED_SHA256 = "75355eb45f4148eff8425302e6bd3d4e6ef03a0344bf1f76bdf8353eaa3c0a05"
REVIEW_DIR = REPO / "audit/convergence_center/second_pass/review_r01"
RENDERS_DIR = REVIEW_DIR / "renders"
REPORT_PATH = REVIEW_DIR / "inspection_report.json"

ARGV = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
AUDIT_ONLY = "--audit-only" in ARGV
RENDER_ONLY = "--render-only" in ARGV


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-12

    def intersect(p1, p2, a, b):
        dc = (a[0] - b[0], a[1] - b[1])
        dp = (p1[0] - p2[0], p1[1] - p2[1])
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        denom = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(denom) < 1e-15:
            return p1
        return ((n1 * dp[0] - n2 * dc[0]) / denom, (n1 * dp[1] - n2 * dc[1]) / denom)

    out = list(subject)
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        inp = out
        out = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(intersect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(intersect(s, e, a, b))
            s = e
    return out


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)


def run_sat_audit(mesh_objs, eps_list=(0.004, 0.006), min_area=0.0020):
    tris = []
    for obj in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        mats = [m.name if m else "<none>" for m in obj.data.materials]
        for f in bm.faces:
            if f.calc_area() < 1e-7:
                continue
            n = f.normal.normalized()
            vs = [v.co.copy() for v in f.verts[:3]]
            d = n.dot(vs[0])
            xs = [v.x for v in vs]
            ys = [v.y for v in vs]
            zs = [v.z for v in vs]
            mname = mats[f.material_index] if f.material_index < len(mats) else "<none>"
            tris.append((obj.name, mname, n, d, vs, (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))))
        bm.free()

    # Quantize normal direction into buckets (same-facing dot >= 0.994)
    buckets = defaultdict(list)
    for idx, t in enumerate(tris):
        n = t[2]
        key = (int(round(n.x * 20)), int(round(n.y * 20)), int(round(n.z * 20)))
        buckets[key].append(idx)

    results = {}
    for eps in eps_list:
        diff_mat = 0
        cross_obj = 0
        same_obj = 0
        samples = []
        for bkey, idxs in buckets.items():
            if len(idxs) < 2:
                continue
            # Sort by plane offset d
            idxs_sorted = sorted(idxs, key=lambda i: tris[i][3])
            m = len(idxs_sorted)
            for a_pos in range(m):
                ia = idxs_sorted[a_pos]
                oa, ma, na, da, vsa, mna, mxa = tris[ia]
                # Build tangent basis once
                ref = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
                u = na.cross(ref).normalized()
                v = na.cross(u).normalized()
                p2a = [(p.dot(u), p.dot(v)) for p in vsa]
                if (p2a[1][0] - p2a[0][0]) * (p2a[2][1] - p2a[0][1]) - (p2a[1][1] - p2a[0][1]) * (p2a[2][0] - p2a[0][0]) < 0:
                    p2a = [p2a[0], p2a[2], p2a[1]]

                for b_pos in range(a_pos + 1, m):
                    ib = idxs_sorted[b_pos]
                    ob, mb, nb, db, vsb, mnb, mxb = tris[ib]
                    if db - da > eps:
                        break
                    if na.dot(nb) < 0.994:
                        continue
                    if (mxa[0] < mnb[0] - eps or mxb[0] < mna[0] - eps or
                        mxa[1] < mnb[1] - eps or mxb[1] < mna[1] - eps or
                        mxa[2] < mnb[2] - eps or mxb[2] < mna[2] - eps):
                        continue
                    p2b = [(p.dot(u), p.dot(v)) for p in vsb]
                    if (p2b[1][0] - p2b[0][0]) * (p2b[2][1] - p2b[0][1]) - (p2b[1][1] - p2b[0][1]) * (p2b[2][0] - p2b[0][0]) < 0:
                        p2b = [p2b[0], p2b[2], p2b[1]]
                    ov = clip_poly_2d(p2a, p2b)
                    area = poly_area_2d(ov)
                    if area >= min_area:
                        if ma != mb:
                            diff_mat += 1
                        if oa != ob:
                            cross_obj += 1
                        else:
                            same_obj += 1
                        if len(samples) < 10:
                            ctr = sum(vsa, Vector((0, 0, 0))) / 3.0
                            samples.append({
                                "objs": [oa, ob],
                                "mats": [ma, mb],
                                "dist_mm": round(abs(db - da) * 1000, 2),
                                "area_cm2": round(area * 10000, 1),
                                "xyz": [round(ctr.x, 3), round(ctr.y, 3), round(ctr.z, 3)],
                            })
        results[f"{int(round(eps * 1000))}mm"] = {
            "diff_mat": diff_mat,
            "cross_obj": cross_obj,
            "same_obj": same_obj,
            "samples": samples,
        }
    return {"triangles_tested": len(tris), "results": results}


def run_mesh_integrity(mesh_objs):
    closed_total = 0
    inverted = []
    non_manifold = 0
    for obj in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bm.faces.ensure_lookup_table()
        non_manifold += sum(1 for e in bm.edges if len(e.link_faces) != 2)
        visited = set()
        for f in bm.faces:
            if f.index in visited:
                continue
            comp = []
            q = deque([f])
            visited.add(f.index)
            while q:
                cur = q.popleft()
                comp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            q.append(nf)
            if not all(len(e.link_faces) == 2 for cf in comp for e in cf.edges):
                continue
            closed_total += 1
            verts_c = list({v for cf in comp for v in cf.verts})
            ctr = sum((v.co for v in verts_c), Vector((0, 0, 0))) / max(1, len(verts_c))
            vol = 0.0
            for cf in comp:
                vs = [v.co - ctr for v in cf.verts]
                v0 = vs[0]
                for k in range(1, len(vs) - 1):
                    vol += v0.dot(vs[k].cross(vs[k + 1])) / 6.0
            if vol < -1e-9:
                inverted.append({"obj": obj.name, "vol": round(vol, 6), "xyz": [round(ctr.x, 3), round(ctr.y, 3), round(ctr.z, 3)]})
        bm.free()
    return {"closed_total": closed_total, "inverted_total": len(inverted), "non_manifold_edges": non_manifold, "samples": inverted[:10]}


def run_forensic_architectural_checks(scene):
    """Targeted independent raycast checks for stairwells, feature stair, restrooms, and ceilings."""
    deps = bpy.context.evaluated_depsgraph_get()

    def hit_mat(obj, poly_idx):
        if obj and obj.type == "MESH" and poly_idx < len(obj.data.polygons):
            mi = obj.data.polygons[poly_idx].material_index
            if mi < len(obj.data.materials) and obj.data.materials[mi]:
                return obj.data.materials[mi].name
        return "<none>"

    # 1. Connector Feature Stair (1F, X=5..13, Y=-25..-21, Z=0..4.5):
    # Find Honey_Oak_Wood stair treads in CONV_Interior_Structure_Partitions or CONV_Interior_Furnishings
    tread_boxes = []
    for obj in bpy.data.objects:
        if obj.type != "MESH" or "Interior" not in obj.name:
            continue
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        mats = [m.name if m else "<none>" for m in obj.data.materials]
        visited = set()
        for f in bm.faces:
            if f.index in visited:
                continue
            mname = mats[f.material_index] if f.material_index < len(mats) else "<none>"
            if mname != "CONV_Honey_Oak_Wood":
                continue
            comp = []
            q = deque([f])
            visited.add(f.index)
            while q:
                cur = q.popleft()
                comp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            q.append(nf)
            vs = [v.co for cf in comp for v in cf.verts]
            xs = [p.x for p in vs]; ys = [p.y for p in vs]; zs = [p.z for p in vs]
            cx, cy, cz = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2
            if 4.0 <= cx <= 14.0 and -26.0 <= cy <= -20.0 and 0.0 <= cz <= 4.6:
                tread_boxes.append({
                    "obj": obj.name,
                    "x": [round(min(xs), 3), round(max(xs), 3)],
                    "y": [round(min(ys), 3), round(max(ys), 3)],
                    "z": [round(min(zs), 3), round(max(zs), 3)],
                })
        bm.free()
    tread_boxes.sort(key=lambda b: b["z"][0])

    # Cast upward rays from each tread center to check ceiling clearance!
    ceiling_blocks = []
    for tb in tread_boxes:
        cx = 0.5 * (tb["x"][0] + tb["x"][1])
        cy = 0.5 * (tb["y"][0] + tb["y"][1])
        ztop = tb["z"][1] + 0.05
        ok, loc, nor, idx, obj, mat = scene.ray_cast(deps, Vector((cx, cy, ztop)), Vector((0, 0, 1)), distance=5.0)
        if ok:
            mname = hit_mat(obj, idx)
            headroom = round(loc.z - tb["z"][1], 3)
            if headroom < 2.05:
                ceiling_blocks.append({"tread_z": tb["z"][1], "hit_z": round(loc.z, 3), "headroom_m": headroom, "hit_obj": obj.name, "hit_mat": mname})

    # Measure floor clearance below lowest tread
    lowest_tread_gap_m = None
    if tread_boxes:
        tb0 = tread_boxes[0]
        cx = 0.5 * (tb0["x"][0] + tb0["x"][1])
        cy = 0.5 * (tb0["y"][0] + tb0["y"][1])
        ok, loc, nor, idx, obj, mat = scene.ray_cast(deps, Vector((cx, cy, tb0["z"][0] - 0.005)), Vector((0, 0, -1)), distance=1.0)
        if ok:
            lowest_tread_gap_m = round(tb0["z"][0] - loc.z, 3)

    # Check 2F guardrail around feature stair opening (Z=4.4..5.6 around X=5..13, Y=-25..-20)
    guardrail_hits_2f = 0
    if tread_boxes:
        xmin = min(b["x"][0] for b in tread_boxes) - 0.3
        xmax = max(b["x"][1] for b in tread_boxes) + 0.3
        ymin = min(b["y"][0] for b in tread_boxes) - 0.3
        ymax = max(b["y"][1] for b in tread_boxes) + 0.3
        # Cast horizontal rays at Z=5.15 (railing height on 2F where floor is ~4.4m) across North/South/West sides of opening
        for t in range(10):
            x = xmin + (xmax - xmin) * (t / 9.0)
            for y0, dy in ((ymin - 0.8, 1.0), (ymax + 0.8, -1.0)):
                ok, loc, nor, idx, obj, mat = scene.ray_cast(deps, Vector((x, y0, 5.15)), Vector((0, dy, 0)), distance=1.2)
                if ok and obj.name != "CONV_Exterior_Cladding_Shell":
                    guardrail_hits_2f += 1

    # 2. Check Fire Stairwell ceiling/slab blockages between 1F->2F and 2F->3F (Central SW-Core X=-5.5..-3.0, Y=-10..-6; North X=1.5..4.5, Y=30..35)
    fire_stair_blocks = []
    for label, cx, cy in (("central_fire_stair", -4.5, -8.5), ("north_fire_stair", 3.0, 32.5)):
        for fl_z in (2.5, 6.8, 11.0, 15.2):
            ok, loc, nor, idx, obj, mat = scene.ray_cast(deps, Vector((cx, cy, fl_z)), Vector((0, 0, 1)), distance=2.5)
            if ok:
                mname = hit_mat(obj, idx)
                if "Ceiling" in mname or "Carpet" in mname or "Concrete_Floor" in mname:
                    fire_stair_blocks.append({"stair": label, "from_z": fl_z, "hit_z": round(loc.z, 3), "hit_mat": mname})

    # 3. Check Restroom doorway openings on 1F (Men's Y~-16.5, Women's Y~-13.5, X~-2..5)
    restroom_openings = {}
    for label, ry in (("1f_mens_restroom", -16.4), ("1f_womens_restroom", -13.0)):
        # Cast outward horizontal rays in +X, -X, +Y, -Y at Z=1.1m from inside room (X=1.5, Y=ry)
        dirs = {"+X": Vector((1, 0, 0)), "-X": Vector((-1, 0, 0)), "+Y": Vector((0, 1, 0)), "-Y": Vector((0, -1, 0))}
        res = {}
        for dname, dvec in dirs.items():
            ok, loc, nor, idx, obj, mat = scene.ray_cast(deps, Vector((1.5, ry, 1.1)), dvec, distance=10.0)
            res[dname] = {"dist_m": round((loc - Vector((1.5, ry, 1.1))).length, 2) if ok else None, "mat": hit_mat(obj, idx) if ok else None}
        restroom_openings[label] = res

    return {
        "feature_stair_tread_count": len(tread_boxes),
        "feature_stair_lowest_tread_z": tread_boxes[0]["z"] if tread_boxes else None,
        "feature_stair_highest_tread_z": tread_boxes[-1]["z"] if tread_boxes else None,
        "feature_stair_lowest_tread_gap_above_floor_m": lowest_tread_gap_m,
        "feature_stair_treads_blocked_by_ceiling_count": len(ceiling_blocks),
        "feature_stair_ceiling_block_samples": ceiling_blocks[:8],
        "feature_stair_2f_guardrail_hits": guardrail_hits_2f,
        "fire_stair_ceiling_blocks": fire_stair_blocks,
        "restroom_ray_probes": restroom_openings,
    }


def setup_cycles(scene, use_gpu=True):
    scene.render.engine = "CYCLES"
    scene.cycles.use_denoising = True
    scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    scene.cycles.use_auto_tile = True
    scene.cycles.tile_size = 256
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"

    if use_gpu:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        gpu_ok = False
        for d in prefs.devices:
            if d.type == "METAL":
                d.use = True
                gpu_ok = True
            else:
                d.use = False
        if gpu_ok:
            scene.cycles.device = "GPU"
            scene.cycles.samples = 40
            return "GPU"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    return "CPU"


def set_sky(scene, el_deg=34.0, az_deg=210.0, strength=0.80):
    if not scene.world:
        scene.world = bpy.data.worlds.new("AuditWorld")
    w = scene.world
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(el_deg)
    sky.sun_rotation = math.radians(az_deg)
    sky.air_density = 1.1
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def point_cam(cam_obj, loc, tgt, lens=28.0):
    cam_obj.location = Vector(loc)
    direction = Vector(tgt) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 500.0


def run_audit():
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
    scene = bpy.context.scene
    sha = sha256_file(ASSET_PATH)

    colls = list(scene.collection.children)
    sole_coll = colls[0] if len(colls) == 1 else None
    root = bpy.data.objects.get("AssetRoot_convergence_center")
    all_objs = list(bpy.data.objects)
    mesh_objs = [o for o in all_objs if o.type == "MESH"]
    light_objs = [o for o in all_objs if o.type == "LIGHT"]
    unparented = [o.name for o in all_objs if o != root and o.parent != root]
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None]
    massing_blocks = [
        db.name for coll_db in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.collections, bpy.data.images)
        for db in coll_db if "massing" in db.name.lower()
    ]
    flat_mats = []
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            flat_mats.append(m.name)
            continue
        if len(m.node_tree.nodes) <= 2:
            flat_mats.append(m.name)
    bad_lights = [o.name for o in light_objs if getattr(o, "visible_camera", True)]

    xs, ys, zs = [], [], []
    total_verts = 0
    for o in mesh_objs:
        total_verts += len(o.data.vertices)
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            xs.append(w.x); ys.append(w.y); zs.append(w.z)

    sat = run_sat_audit(mesh_objs)
    integrity = run_mesh_integrity(mesh_objs)
    forensic = run_forensic_architectural_checks(scene)

    report = {
        "building_id": "convergence_center",
        "revision": "revision_r01",
        "asset_path": str(ASSET_PATH),
        "asset_bytes": ASSET_PATH.stat().st_size,
        "asset_sha256": sha,
        "sha256_matches_expected": sha == EXPECTED_SHA256,
        "blender_version": bpy.app.version_string.split()[0],
        "bounds": {"x": [round(min(xs), 4), round(max(xs), 4)], "y": [round(min(ys), 4), round(max(ys), 4)], "z": [round(min(zs), 4), round(max(zs), 4)]},
        "contract": {
            "scene": scene.name,
            "sole_collection": sole_coll.name if sole_coll else None,
            "coll_props": {k: (list(sole_coll[k]) if hasattr(sole_coll[k], "to_list") else sole_coll[k]) for k in sole_coll.keys()} if sole_coll else {},
            "root_ok": root is not None and tuple(round(v, 5) for v in root.location) == (0.0, 0.0, 0.0),
            "unparented": unparented,
            "cameras": sum(1 for o in all_objs if o.type == "CAMERA"),
            "fonts": sum(1 for o in all_objs if o.type == "FONT"),
            "libs": len(bpy.data.libraries),
            "massing_datablocks": len(massing_blocks),
            "packed_imgs": len(bpy.data.images) - len(unpacked_imgs),
            "unpacked_imgs": unpacked_imgs,
            "lights_count": len(light_objs),
            "bad_lights": bad_lights,
            "mesh_count": len(mesh_objs),
            "total_verts": total_verts,
        },
        "materials_total": len(bpy.data.materials),
        "flat_2node_materials": flat_mats,
        "sat": sat,
        "integrity": integrity,
        "forensic_checks": forensic,
        "elapsed_s": round(time.time() - t0, 2),
    }

    REVIEW_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"R208 R01 AUDIT DONE in {report['elapsed_s']}s | sha_ok={report['sha256_matches_expected']} | "
          f"SAT4={sat['results']['4mm']['diff_mat']}/{sat['results']['4mm']['cross_obj']}/{sat['results']['4mm']['same_obj']} | "
          f"inv={integrity['inverted_total']}/{integrity['closed_total']} | nm={integrity['non_manifold_edges']} | "
          f"stair_ceil_blk={forensic['feature_stair_treads_blocked_by_ceiling_count']} | "
          f"stair_float_gap={forensic['feature_stair_lowest_tread_gap_above_floor_m']}m | "
          f"stair_2f_guard={forensic['feature_stair_2f_guardrail_hits']} | "
          f"fire_stair_blk={len(forensic['fire_stair_ceiling_blocks'])}")


def run_renders():
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
    scene = bpy.context.scene
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)

    cam_data = bpy.data.cameras.new("VerifierCam")
    cam_obj = bpy.data.objects.new("VerifierCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    probes = [
        # Exterior probes
        ("r01_v_ext_01_sw_plaza_trees_monument", (-18.0, -56.0, 2.6), (-4.0, -44.0, 3.0), 32.0, 34.0, 210.0, 0.80, 0.0),
        ("r01_v_ext_02_west_connector_veil", (-44.0, -24.5, 9.5), (-15.0, -23.5, 10.5), 34.0, 32.0, 230.0, 0.80, 0.0),
        ("r01_v_ext_03_east_generator_arborvitae", (33.0, 31.0, 3.2), (20.8, 24.8, 1.5), 32.0, 36.0, 60.0, 0.80, 0.0),
        # Interior forensic probes
        ("r01_v_int_01_connector_stair_blocked", (1.2, -25.2, 1.65), (9.8, -22.8, 2.30), 22.0, 34.0, 210.0, 0.40, 0.45),
        ("r01_v_int_02_2f_stair_opening_unguarded", (2.5, -24.5, 6.20), (10.0, -22.5, 4.10), 22.0, 34.0, 210.0, 0.40, 0.45),
        ("r01_v_int_03_2f_kitchenette_monoliths", (-4.5, 39.0, 5.90), (-11.5, 34.5, 5.60), 24.0, 34.0, 210.0, 0.40, 0.45),
        ("r01_v_int_04_foundry_cafe_clip", (-12.5, 24.5, 1.80), (-8.5, 35.5, 1.60), 26.0, 34.0, 210.0, 0.40, 0.45),
        ("r01_v_int_05_1f_restroom_access_core", (10.5, -15.0, 1.85), (2.5, -15.0, 1.50), 22.0, 34.0, 210.0, 0.40, 0.50),
    ]

    mode = setup_cycles(scene, use_gpu=True)
    for name, loc, tgt, lens, el, az, st, exp in probes:
        set_sky(scene, el, az, st)
        scene.view_settings.exposure = exp
        point_cam(cam_obj, loc, tgt, lens)
        out_path = RENDERS_DIR / f"{name}.png"
        scene.render.filepath = str(out_path)
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as e:
            print(f"[WARN] GPU render failed for {name}: {e}; falling back to CPU")
            mode = setup_cycles(scene, use_gpu=False)
            bpy.ops.render.render(write_still=True)
        print(f"RENDERED ({mode}): {out_path.name}")


if __name__ == "__main__":
    if AUDIT_ONLY:
        run_audit()
    elif RENDER_ONLY:
        run_renders()
    else:
        run_audit()
        run_renders()
