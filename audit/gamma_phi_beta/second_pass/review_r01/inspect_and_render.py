#!/usr/bin/env python3
"""Independent Second-Pass Forensic Audit & Verification Probe Renderer
R212 Gamma Phi Beta (gamma_phi_beta) — review_r01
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
ASSET_PATH = REPO / "modular/buildings/gamma_phi_beta.blend"
EXPECTED_SHA256 = "6962cb65f590b64a71bd6d720c8c2ba59f9f8429f64dc718fb7716dddcf86bf7"
REVIEW_DIR = REPO / "audit/gamma_phi_beta/second_pass/review_r01"
RENDERS_DIR = REVIEW_DIR / "renders"
REPORT_PATH = REVIEW_DIR / "inspection_report.json"

UX, UY = 0.910548, 0.413402
VX, VY = -0.413402, 0.910548

ARGV = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
AUDIT_ONLY = "--audit-only" in ARGV
RENDER_ONLY = "--render-only" in ARGV


def uvz(u, v, z):
    return Vector((u * UX + v * VX, u * UY + v * VY, z))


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


def run_sat_audit(mesh_objs, eps_list=(0.004, 0.006), min_area=0.0001):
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
            xs = [v.x for v in vs]; ys = [v.y for v in vs]; zs = [v.z for v in vs]
            mname = mats[f.material_index] if f.material_index < len(mats) else "<none>"
            tris.append((obj.name, mname, n, d, vs, (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))))
        bm.free()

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
            idxs_sorted = sorted(idxs, key=lambda i: tris[i][3])
            m = len(idxs_sorted)
            for a_pos in range(m):
                ia = idxs_sorted[a_pos]
                oa, ma, na, da, vsa, mna, mxa = tris[ia]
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
                    area = poly_area_2d(clip_poly_2d(p2a, p2b))
                    if area >= min_area:
                        if ma != mb:
                            diff_mat += 1
                        if oa != ob:
                            cross_obj += 1
                        else:
                            same_obj += 1
                        if len(samples) < 10:
                            ctr = sum(vsa, Vector((0, 0, 0))) / 3.0
                            samples.append({"objs": [oa, ob], "mats": [ma, mb], "dist_mm": round(abs(db - da) * 1000, 2), "area_cm2": round(area * 10000, 2), "xyz": [round(ctr.x, 3), round(ctr.y, 3), round(ctr.z, 3)]})
        results[f"{int(round(eps * 1000))}mm"] = {"diff_mat": diff_mat, "cross_obj": cross_obj, "same_obj": same_obj, "samples": samples}
    return {"triangles_tested": len(tris), "results": results}


def run_integrity_and_floating(mesh_objs, thresh=0.018):
    closed_total = 0
    inverted = []
    non_manifold = 0
    comps = []

    for obj in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        mats = [m.name if m else "<none>" for m in obj.data.materials]
        non_manifold += sum(1 for e in bm.edges if len(e.link_faces) != 2)

        visited = set()
        for f in bm.faces:
            if f.index in visited:
                continue
            cfaces = []
            q = deque([f])
            visited.add(f.index)
            while q:
                cur = q.popleft()
                cfaces.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            q.append(nf)
            if all(len(e.link_faces) == 2 for cf in cfaces for e in cf.edges):
                closed_total += 1
                vc = list({v for cf in cfaces for v in cf.verts})
                ctr = sum((v.co for v in vc), Vector((0, 0, 0))) / max(1, len(vc))
                vol = 0.0
                for cf in cfaces:
                    vs = [v.co - ctr for v in cf.verts]
                    v0 = vs[0]
                    for k in range(1, len(vs) - 1):
                        vol += v0.dot(vs[k].cross(vs[k + 1])) / 6.0
                if vol < -1e-9:
                    inverted.append({"obj": obj.name, "vol": round(vol, 6), "xyz": [round(ctr.x, 3), round(ctr.y, 3), round(ctr.z, 3)]})

            vmap = {}
            cverts = []
            ctris = []
            for cf in cfaces:
                fvs = []
                for v in cf.verts:
                    if v.index not in vmap:
                        vmap[v.index] = len(cverts)
                        cverts.append(v.co.copy())
                    fvs.append(vmap[v.index])
                for k in range(1, len(fvs) - 1):
                    ctris.append((fvs[0], fvs[k], fvs[k + 1]))
            xs = [v.x for v in cverts]; ys = [v.y for v in cverts]; zs = [v.z for v in cverts]
            mname = mats[cfaces[0].material_index] if cfaces[0].material_index < len(mats) else "<none>"
            comps.append({
                "id": len(comps), "obj": obj.name, "mat": mname, "verts": cverts, "tris": ctris,
                "bvh": BVHTree.FromPolygons(cverts, ctris),
                "mn": (min(xs), min(ys), min(zs)), "mx": (max(xs), max(ys), max(zs)),
            })
        bm.free()

    # Spatial grid BFS from Z <= 0.12 m
    CELL = 1.5
    grid = defaultdict(list)
    for c in comps:
        x0 = int(math.floor((c["mn"][0] - thresh) / CELL)); x1 = int(math.floor((c["mx"][0] + thresh) / CELL))
        y0 = int(math.floor((c["mn"][1] - thresh) / CELL)); y1 = int(math.floor((c["mx"][1] + thresh) / CELL))
        z0 = int(math.floor((c["mn"][2] - thresh) / CELL)); z1 = int(math.floor((c["mx"][2] + thresh) / CELL))
        for gx in range(x0, x1 + 1):
            for gy in range(y0, y1 + 1):
                for gz in range(z0, z1 + 1):
                    grid[(gx, gy, gz)].append(c["id"])

    def touches(ca, cb):
        if ca["bvh"].overlap(cb["bvh"]):
            return True
        for src, dst in ((ca, cb), (cb, ca)):
            b = dst["bvh"]
            for v in src["verts"]:
                loc, _, _, d = b.find_nearest(v, thresh)
                if loc is not None and d <= thresh:
                    return True
        return False

    grounded = set()
    q = deque()
    for c in comps:
        if c["mn"][2] <= 0.12:
            grounded.add(c["id"])
            q.append(c["id"])

    while q:
        cid = q.popleft()
        ca = comps[cid]
        x0 = int(math.floor((ca["mn"][0] - thresh) / CELL)); x1 = int(math.floor((ca["mx"][0] + thresh) / CELL))
        y0 = int(math.floor((ca["mn"][1] - thresh) / CELL)); y1 = int(math.floor((ca["mx"][1] + thresh) / CELL))
        z0 = int(math.floor((ca["mn"][2] - thresh) / CELL)); z1 = int(math.floor((ca["mx"][2] + thresh) / CELL))
        seen = set()
        for gx in range(x0, x1 + 1):
            for gy in range(y0, y1 + 1):
                for gz in range(z0, z1 + 1):
                    for nid in grid[(gx, gy, gz)]:
                        if nid in grounded or nid in seen:
                            continue
                        seen.add(nid)
                        cb = comps[nid]
                        if (ca["mx"][0] + thresh < cb["mn"][0] or cb["mx"][0] + thresh < ca["mn"][0] or
                            ca["mx"][1] + thresh < cb["mn"][1] or cb["mx"][1] + thresh < ca["mn"][1] or
                            ca["mx"][2] + thresh < cb["mn"][2] or cb["mx"][2] + thresh < ca["mn"][2]):
                            continue
                        if touches(ca, cb):
                            grounded.add(nid)
                            q.append(nid)

    floating = []
    for c in comps:
        if c["id"] not in grounded:
            ctr = ((c["mn"][0] + c["mx"][0]) / 2, (c["mn"][1] + c["mx"][1]) / 2, (c["mn"][2] + c["mx"][2]) / 2)
            floating.append({"obj": c["obj"], "mat": c["mat"], "xyz": [round(v, 3) for v in ctr]})

    return {
        "closed_total": closed_total, "inverted_total": len(inverted), "non_manifold_edges": non_manifold,
        "inverted_samples": inverted[:10],
        "total_components": len(comps), "grounded_components": len(grounded),
        "floating_gt_18mm": len(floating), "floating_samples": floating[:15],
    }


def run_glazing_sky_and_forensic(scene, mesh_objs, light_objs):
    av, ap, aoff = [], [], 0
    for o in mesh_objs:
        mw = o.matrix_world
        av.extend(mw @ v.co for v in o.data.vertices)
        ap.extend([vi + aoff for vi in p.vertices] for p in o.data.polygons)
        aoff += len(o.data.vertices)
    all_bvh = BVHTree.FromPolygons(av, ap)

    # Sky leaks from all lights
    sky_leaks = []
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for lo in light_objs:
        lp = lo.matrix_world.translation
        hits = 0
        for k in range(64):
            y = 0.08 + 0.91 * (k + 0.5) / 64.0
            r = math.sqrt(max(0.0, 1.0 - y * y))
            th = golden * k
            d = Vector((math.cos(th) * r, math.sin(th) * r, y)).normalized()
            if all_bvh.ray_cast(lp, d, 80.0)[0] is None:
                hits += 1
        if hits > 0:
            sky_leaks.append({"light": lo.name, "xyz": [round(lp.x, 2), round(lp.y, 2), round(lp.z, 2)], "leak_rays": hits})

    # Stairwell ceiling / headroom check in BOTH NNW and SSE towers across L1->L2 & L2->L3
    deps = bpy.context.evaluated_depsgraph_get()
    stair_blocks = []
    for label, u_c, v_c in (("NNW_tower", -1.5, 17.8), ("SSE_tower", 1.75, -17.8)):
        for z0 in (2.2, 5.7):
            ok, loc, nor, idx, obj, mat = scene.ray_cast(deps, uvz(u_c, v_c, z0), Vector((0, 0, 1)), distance=1.8)
            if ok and obj.name == "GPB_Int_WallsSlabs":
                stair_blocks.append({"tower": label, "from_z": z0, "hit_z": round(loc.z, 3), "obj": obj.name})

    # Shader audit: Object-coord TexBrick, /tmp paths, frosted glass presence
    obj_coord_bricks = []
    for m in bpy.data.materials:
        if not m.node_tree:
            continue
        for nd in m.node_tree.nodes:
            if nd.type == "TEX_BRICK" and nd.inputs["Vector"].is_linked:
                lk = nd.inputs["Vector"].links[0]
                if lk.from_node.type == "MAPPING" and lk.from_node.inputs["Vector"].is_linked:
                    lk = lk.from_node.inputs["Vector"].links[0]
                if lk.from_socket.name != "UV":
                    obj_coord_bricks.append({"mat": m.name, "src": f"{lk.from_node.type}.{lk.from_socket.name}"})

    tmp_img_paths = [im.name for im in bpy.data.images if "/tmp/" in (im.filepath or "")]
    frosted_glass_mats = [m.name for m in bpy.data.materials if "frost" in m.name.lower()]

    return {
        "direct_sky_leaks_count": len(sky_leaks),
        "direct_sky_leaks": sky_leaks[:10],
        "stairwell_slab_blocks": stair_blocks,
        "object_coord_texbrick_count": len(obj_coord_bricks),
        "object_coord_texbrick": obj_coord_bricks,
        "tmp_image_paths": tmp_img_paths,
        "frosted_glass_materials": frosted_glass_mats,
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
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - None"
    except Exception:
        scene.view_settings.look = "None"

    if use_gpu:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        gpu_ok = False
        for d in prefs.devices:
            d.use = (d.type == "METAL")
            if d.type == "METAL":
                gpu_ok = True
        if gpu_ok:
            scene.cycles.device = "GPU"
            scene.cycles.samples = 36
            return "GPU"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    return "CPU"


def set_sky_and_ground(scene):
    w = bpy.data.worlds.new("_VerifierR212Sky")
    scene.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(150.0)
    sky.air_density = 1.1
    bg.inputs["Strength"].default_value = 0.55
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=90.0)
    me = bpy.data.meshes.new("_VerifierGround")
    bm.to_mesh(me)
    bm.free()
    gp = bpy.data.objects.new("_VerifierGround", me)
    gp.location = Vector((0, 0, -0.004))
    scene.collection.objects.link(gp)
    mat = bpy.data.materials.new("_VerifierGroundMat")
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.22, 0.09, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(mat)
    return sky, bg


def run_audit():
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
    scene = bpy.context.scene
    sha = sha256_file(ASSET_PATH)

    colls = list(scene.collection.children)
    sole_coll = colls[0] if len(colls) == 1 else None
    root = bpy.data.objects.get("AssetRoot_gamma_phi_beta")
    all_objs = list(bpy.data.objects)
    mesh_objs = [o for o in all_objs if o.type == "MESH"]
    light_objs = [o for o in all_objs if o.type == "LIGHT"]
    unparented = [o.name for o in all_objs if o != root and o.parent != root]
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None]
    massing_blocks = [
        db.name for coll_db in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.collections, bpy.data.images)
        for db in coll_db if "massing" in db.name.lower()
    ]
    flat_mats = [m.name for m in bpy.data.materials if not m.node_tree or len(m.node_tree.nodes) <= 2]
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
    integ_float = run_integrity_and_floating(mesh_objs)
    forensic = run_glazing_sky_and_forensic(scene, mesh_objs, light_objs)

    report = {
        "building_id": "gamma_phi_beta",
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
            "root_ok": root is not None and tuple(round(v, 5) for v in root.location) == (0.0, 0.0, 0.0),
            "unparented": unparented,
            "cameras": sum(1 for o in all_objs if o.type == "CAMERA"),
            "fonts": sum(1 for o in all_objs if o.type == "FONT"),
            "curves": sum(1 for o in all_objs if o.type == "CURVE"),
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
        "integrity_and_floating": integ_float,
        "forensic": forensic,
        "elapsed_s": round(time.time() - t0, 2),
    }

    REVIEW_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    r4 = sat["results"]["4mm"]; r6 = sat["results"]["6mm"]
    print(f"R212 R01 AUDIT DONE in {report['elapsed_s']}s | sha_ok={report['sha256_matches_expected']} | "
          f"SAT4={r4['diff_mat']}/{r4['cross_obj']}/{r4['same_obj']} SAT6={r6['diff_mat']}/{r6['cross_obj']}/{r6['same_obj']} | "
          f"inv={integ_float['inverted_total']}/{integ_float['closed_total']} nm={integ_float['non_manifold_edges']} | "
          f"float18={integ_float['floating_gt_18mm']} | sky_leaks={forensic['direct_sky_leaks_count']} | "
          f"stair_blk={len(forensic['stairwell_slab_blocks'])} | obj_brick={forensic['object_coord_texbrick_count']} | "
          f"tmp_imgs={len(forensic['tmp_image_paths'])} | frosted={forensic['frosted_glass_materials']}")


def run_renders():
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
    scene = bpy.context.scene
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)
    sky, bg = set_sky_and_ground(scene)

    cam_d = bpy.data.cameras.new("_VerifierCam")
    cam_o = bpy.data.objects.new("_VerifierCam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    probes = [
        ("r01_v_ext_01_nnw_entry_shrubs_color", (6.2, 24.5, 2.2), (2.2, 16.5, 2.0), 30.0, 150.0, 0.55, -0.15),
        ("r01_v_ext_02_wsw_bath_windows", (-24.0, 2.5, 6.2), (-10.0, 3.0, 6.0), 38.0, 220.0, 0.55, -0.15),
        ("r01_v_int_01_dining_centerpieces", (-7.8, 6.2, 1.50), (-3.5, 1.2, 1.15), 26.0, 150.0, 0.35, 0.30),
        ("r01_v_int_02_kitchen_cooler_ceiling", (-8.5, -13.0, 1.80), (-3.5, -6.5, 1.55), 22.0, 150.0, 0.35, 0.30),
        ("r01_v_int_03_director_ensuite_bath", (7.8, -14.2, 1.55), (2.5, -13.5, 1.25), 22.0, 150.0, 0.35, 0.35),
        ("r01_v_int_04_1f_powder_and_laundry", (4.2, -5.8, 1.55), (2.4, -9.2, 1.15), 20.0, 150.0, 0.35, 0.35),
        ("r01_v_int_05_2f_bath_exterior_window", (-3.5, 3.8, 5.10), (-9.8, 3.0, 4.90), 24.0, 220.0, 0.45, 0.30),
        ("r01_v_int_06_2f_study_lounge", (9.0, -3.5, 5.10), (3.5, -0.5, 4.60), 22.0, 150.0, 0.35, 0.35),
    ]

    mode = setup_cycles(scene, use_gpu=True)
    for name, loc_uv, tgt_uv, lens, az, strg, exp in probes:
        sky.sun_rotation = math.radians(az)
        bg.inputs["Strength"].default_value = strg
        scene.view_settings.exposure = exp
        loc = uvz(*loc_uv)
        tgt = uvz(*tgt_uv)
        cam_o.location = loc
        cam_o.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
        cam_d.lens = lens
        cam_d.clip_start = 0.05
        cam_d.clip_end = 400.0
        out = RENDERS_DIR / f"{name}.png"
        scene.render.filepath = str(out)
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as e:
            print(f"[WARN] GPU failed on {name}: {e}; CPU fallback")
            mode = setup_cycles(scene, use_gpu=False)
            bpy.ops.render.render(write_still=True)
        print(f"RENDERED ({mode}): {out.name}")


if __name__ == "__main__":
    if AUDIT_ONLY:
        run_audit()
    elif RENDER_ONLY:
        run_renders()
    else:
        run_audit()
        run_renders()
