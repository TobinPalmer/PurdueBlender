#!/usr/bin/env python3
"""Independent verifier-2 fresh-open audit & verification probe renderer for R144 Wood Street Parking Garage (PGW) review_r01."""

import hashlib
import json
import math
import os
import sys
import time
from collections import defaultdict, deque

import bmesh
import bpy
from mathutils import Vector

REPO = "/Users/tobin/Documents/Code/Blender/PurdueMap"
BLDG_ID = "massing_wood_street_garage_pgw_2fa056e"
ASSET_PATH = os.path.join(REPO, "modular/buildings", f"{BLDG_ID}.blend")
EXPECTED_SHA = "ca74db47741d008da369ff6e8e814d83ff697b1eb546c4358259e530ff078d6d"
OUT_DIR = os.path.join(REPO, f"audit/{BLDG_ID}/second_pass/review_r01")
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")

os.makedirs(RENDERS_DIR, exist_ok=True)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        denom = dx1 * dy2 - dy1 * dx2
        if abs(denom) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / denom
        return (p1[0] + t * dx1, p1[1] + t * dy1)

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
    return abs(a) * 0.5


def exact_sat_aabb_sweep(meshes, thresholds=(0.004, 0.006)):
    tris = []
    for obj in meshes:
        mw = obj.matrix_world
        me = obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        mats = [m.name if m else "<none>" for m in me.materials]
        for f in bm.faces:
            verts = [mw @ v.co for v in f.verts]
            e1 = verts[1] - verts[0]
            e2 = verts[2] - verts[0]
            cross = e1.cross(e2)
            area = 0.5 * cross.length
            if area < 1e-7:
                continue
            n = cross.normalized()
            mat_name = mats[f.material_index] if f.material_index < len(mats) else "<none>"
            xs = (verts[0].x, verts[1].x, verts[2].x)
            ys = (verts[0].y, verts[1].y, verts[2].y)
            zs = (verts[0].z, verts[1].z, verts[2].z)
            tris.append((obj.name, mat_name, verts, n, n.dot(verts[0]), (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))))
        bm.free()

    max_t = max(thresholds)
    order = sorted(range(len(tris)), key=lambda idx: tris[idx][5][0])
    res = {f"{int(t*1000)}mm": {"diff_mat": 0, "cross_obj": 0, "same_obj": 0, "samples": []} for t in thresholds}

    def ensure_ccw(p):
        s = (p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[1][1] - p[0][1]) * (p[2][0] - p[0][0])
        return p if s >= 0 else [p[0], p[2], p[1]]

    n_tris = len(order)
    for a_pos in range(n_tris):
        i = order[a_pos]
        o1, m1, v1, n1, d1, b1 = tris[i]
        x1_max = b1[1] + max_t
        for b_pos in range(a_pos + 1, n_tris):
            j = order[b_pos]
            b2 = tris[j][5]
            if b2[0] > x1_max:
                break
            if b1[3] + max_t < b2[2] or b2[3] + max_t < b1[2]:
                continue
            if b1[5] + max_t < b2[4] or b2[5] + max_t < b1[4]:
                continue
            o2, m2, v2, n2, d2, _ = tris[j]
            if n1.dot(n2) < 0.994:
                continue
            plane_dist = abs(n1.dot(v2[0]) - d1)
            if plane_dist > max_t:
                continue
            ax = max(range(3), key=lambda k: abs(n1[k]))
            i1, i2 = [k for k in range(3) if k != ax]
            p1 = [(v[i1], v[i2]) for v in v1]
            p2 = [(v[i1], v[i2]) for v in v2]
            ov = clip_poly_2d(ensure_ccw(p1), ensure_ccw(p2))
            area = poly_area_2d(ov)
            if area < 1e-5:
                continue
            for t in thresholds:
                if plane_dist <= t:
                    tk = f"{int(t*1000)}mm"
                    if m1 != m2:
                        res[tk]["diff_mat"] += 1
                        cat = "diff_mat"
                    elif o1 != o2:
                        res[tk]["cross_obj"] += 1
                        cat = "cross_obj"
                    else:
                        res[tk]["same_obj"] += 1
                        cat = "same_obj"
                    if len(res[tk]["samples"]) < 15:
                        c = (v1[0] + v1[1] + v1[2]) / 3.0
                        res[tk]["samples"].append(
                            {"cat": cat, "o1": o1, "m1": m1, "o2": o2, "m2": m2, "dist_mm": round(plane_dist * 1000, 2), "area_cm2": round(area * 1e4, 2), "xyz": [round(c.x, 3), round(c.y, 3), round(c.z, 3)]}
                        )
    return {"triangles_tested": len(tris), "results": res}


def integrity_and_bfs_floating(meshes):
    closed_total = 0
    inverted_total = 0
    non_manifold_edges = 0
    inverted_samples = []
    components = []

    for obj in meshes:
        mw = obj.matrix_world
        me = obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        mats = [m.name if m else "<none>" for m in me.materials]

        for e in bm.edges:
            if len(e.link_faces) != 2:
                non_manifold_edges += 1

        visited = set()
        for f in bm.faces:
            if f.index in visited:
                continue
            q = deque([f])
            visited.add(f.index)
            comp_faces = []
            while q:
                cf = q.popleft()
                comp_faces.append(cf)
                for e in cf.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            q.append(nf)

            comp_edges = set()
            comp_verts = set()
            comp_mats = set()
            for cf in comp_faces:
                comp_mats.add(mats[cf.material_index] if cf.material_index < len(mats) else "<none>")
                for e in cf.edges:
                    comp_edges.add(e)
                for v in cf.verts:
                    comp_verts.add(v)
            is_closed = all(len(e.link_faces) == 2 for e in comp_edges)
            wpts = [mw @ v.co for v in comp_verts]
            xs = [p.x for p in wpts]
            ys = [p.y for p in wpts]
            zs = [p.z for p in wpts]
            cmin = Vector((min(xs), min(ys), min(zs)))
            cmax = Vector((max(xs), max(ys), max(zs)))
            components.append((obj.name, sorted(comp_mats), cmin, cmax, is_closed))

            if is_closed:
                closed_total += 1
                ref = (cmin + cmax) * 0.5
                vol = 0.0
                for cf in comp_faces:
                    vs = [mw @ v.co - ref for v in cf.verts]
                    for k in range(1, len(vs) - 1):
                        vol += vs[0].dot(vs[k].cross(vs[k + 1])) / 6.0
                if vol < -1e-9:
                    inverted_total += 1
                    if len(inverted_samples) < 10:
                        inverted_samples.append({"obj": obj.name, "mats": sorted(comp_mats)[:3], "vol": round(vol, 6), "xyz": [round(ref.x, 3), round(ref.y, 3), round(ref.z, 3)]})
        bm.free()

    tol = 0.018
    n = len(components)
    grounded = [False] * n
    q = deque()
    for i, (_, _, cmin, _, _) in enumerate(components):
        if cmin.z <= 0.12:
            grounded[i] = True
            q.append(i)

    cell_size = 1.0
    grid = defaultdict(list)
    for i, (_, _, cmin, cmax, _) in enumerate(components):
        gx0 = int(math.floor((cmin.x - tol) / cell_size))
        gx1 = int(math.floor((cmax.x + tol) / cell_size))
        gy0 = int(math.floor((cmin.y - tol) / cell_size))
        gy1 = int(math.floor((cmax.y + tol) / cell_size))
        gz0 = int(math.floor((cmin.z - tol) / cell_size))
        gz1 = int(math.floor((cmax.z + tol) / cell_size))
        for gx in range(gx0, gx1 + 1):
            for gy in range(gy0, gy1 + 1):
                for gz in range(gz0, gz1 + 1):
                    grid[(gx, gy, gz)].append(i)

    while q:
        cur = q.popleft()
        _, _, amin, amax, _ = components[cur]
        gx0 = int(math.floor((amin.x - tol) / cell_size))
        gx1 = int(math.floor((amax.x + tol) / cell_size))
        gy0 = int(math.floor((amin.y - tol) / cell_size))
        gy1 = int(math.floor((amax.y + tol) / cell_size))
        gz0 = int(math.floor((amin.z - tol) / cell_size))
        gz1 = int(math.floor((amax.z + tol) / cell_size))
        cand = set()
        for gx in range(gx0, gx1 + 1):
            for gy in range(gy0, gy1 + 1):
                for gz in range(gz0, gz1 + 1):
                    cand.update(grid[(gx, gy, gz)])
        for j in cand:
            if grounded[j]:
                continue
            _, _, bmin, bmax, _ = components[j]
            if (
                amin.x <= bmax.x + tol
                and amax.x >= bmin.x - tol
                and amin.y <= bmax.y + tol
                and amax.y >= bmin.y - tol
                and amin.z <= bmax.z + tol
                and amax.z >= bmin.z - tol
            ):
                grounded[j] = True
                q.append(j)

    floating_samples = []
    floating_count = 0
    for i, (oname, mats, cmin, cmax, _) in enumerate(components):
        if not grounded[i]:
            floating_count += 1
            if len(floating_samples) < 15:
                floating_samples.append({"obj": oname, "mats": mats[:3], "min_xyz": [round(cmin.x, 3), round(cmin.y, 3), round(cmin.z, 3)], "max_xyz": [round(cmax.x, 3), round(cmax.y, 3), round(cmax.z, 3)]})

    return {
        "closed_total": closed_total,
        "inverted_total": inverted_total,
        "non_manifold_edges": non_manifold_edges,
        "inverted_samples": inverted_samples,
        "total_components": n,
        "grounded_components": sum(grounded),
        "floating_gt_18mm": floating_count,
        "floating_samples": floating_samples,
    }


def forensic_checks(lights):
    flat_2node = []
    obj_brick = []
    wave_wood = []
    tmp_imgs = []
    unpacked_imgs = []
    host_packed_paths = []
    key_mats = {}

    for img in bpy.data.images:
        if img.name == "Render Result":
            continue
        if img.packed_file is None:
            unpacked_imgs.append(img.name)
        if "/tmp/" in (img.filepath or "") or "/var/folders" in (img.filepath or "") or "/Users/" in (img.filepath or ""):
            tmp_imgs.append((img.name, img.filepath))
        for pf in getattr(img, "packed_files", []):
            if "/Users/" in (pf.filepath or "") or "/tmp/" in (pf.filepath or ""):
                host_packed_paths.append((img.name, pf.filepath))

    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            flat_2node.append(m.name)
            continue
        nodes = m.node_tree.nodes
        if len(nodes) <= 2:
            flat_2node.append(m.name)
        bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf and any(k in m.name.lower() for k in ("deck", "concrete", "glass", "door", "booth", "spandrel")):
            key_mats[m.name] = {
                "base_color": [round(c, 3) for c in bsdf.inputs["Base Color"].default_value[:3]],
                "roughness": round(bsdf.inputs["Roughness"].default_value, 3),
                "transmission": round(bsdf.inputs["Transmission Weight"].default_value, 3) if "Transmission Weight" in bsdf.inputs else 0.0,
                "alpha": round(bsdf.inputs["Alpha"].default_value, 3),
            }
        for n in nodes:
            if n.type == "TEX_BRICK":
                for inp in n.inputs:
                    if inp.name == "Vector" and inp.is_linked:
                        if inp.links[0].from_socket.name == "Object":
                            obj_brick.append(m.name)
            if n.type == "TEX_WAVE" and any(k in m.name.lower() for k in ("wood", "oak", "walnut", "door", "trim")):
                wave_wood.append(m.name)

    light_summary = {
        "count": len(lights),
        "energies": sorted(set(round(o.data.energy, 1) for o in lights)),
        "min_energy": min((o.data.energy for o in lights), default=0.0),
        "max_energy": max((o.data.energy for o in lights), default=0.0),
    }

    return {
        "flat_2node_materials": flat_2node,
        "object_coord_texbrick": obj_brick,
        "wave_wood_shaders": wave_wood,
        "unpacked_imgs": unpacked_imgs,
        "tmp_image_paths": tmp_imgs,
        "host_packed_paths": host_packed_paths,
        "key_materials": key_mats,
        "light_summary": light_summary,
    }


def do_audit():
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    scene = bpy.context.scene
    sha = sha256_file(ASSET_PATH)
    objs = list(scene.objects)
    meshes = [o for o in objs if o.type == "MESH"]
    lights = [o for o in objs if o.type == "LIGHT"]
    root = bpy.data.objects.get(f"AssetRoot_{BLDG_ID}")
    coll = bpy.data.collections.get(f"Asset_{BLDG_ID}")

    unparented = [o.name for o in objs if o != root and o.parent != root]
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

    all_pts = []
    total_verts = 0
    for o in meshes:
        mw = o.matrix_world
        total_verts += len(o.data.vertices)
        for v in o.data.vertices:
            all_pts.append(mw @ v.co)
    xs = [p.x for p in all_pts]
    ys = [p.y for p in all_pts]
    zs = [p.z for p in all_pts]

    sat = exact_sat_aabb_sweep(meshes)
    integ = integrity_and_bfs_floating(meshes)
    forensic = forensic_checks(lights)

    report = {
        "building_id": BLDG_ID,
        "revision": "revision_r01",
        "asset_path": ASSET_PATH,
        "asset_bytes": os.path.getsize(ASSET_PATH),
        "asset_sha256": sha,
        "sha256_matches_expected": (sha == EXPECTED_SHA),
        "blender_version": bpy.app.version_string,
        "bounds": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
        },
        "contract": {
            "scene": scene.name,
            "sole_collection": coll.name if coll and len(scene.collection.children) == 1 else [c.name for c in scene.collection.children],
            "root_ok": (root is not None and root.location.length < 1e-6),
            "unparented": unparented,
            "cameras": len([o for o in objs if o.type == "CAMERA"]),
            "fonts": len([o for o in objs if o.type == "FONT"]),
            "curves": len([o for o in objs if o.type == "CURVE"]),
            "libs": len(bpy.data.libraries),
            "packed_imgs": len([i for i in bpy.data.images if i.name != "Render Result" and i.packed_file is not None]),
            "lights_count": len(lights),
            "bad_lights": bad_lights,
            "mesh_count": len(meshes),
            "mesh_names": [o.name for o in meshes],
            "total_verts": total_verts,
        },
        "materials_total": len(bpy.data.materials),
        "sat": sat,
        "integrity_and_floating": integ,
        "forensic": forensic,
        "elapsed_s": round(time.time() - t0, 1),
    }

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    s4 = sat["results"]["4mm"]
    s6 = sat["results"]["6mm"]
    print(
        f"R144 R01 AUDIT DONE in {report['elapsed_s']}s | sha_ok={report['sha256_matches_expected']} | "
        f"SAT4={s4['diff_mat']}/{s4['cross_obj']}/{s4['same_obj']} SAT6={s6['diff_mat']}/{s6['cross_obj']}/{s6['same_obj']} | "
        f"inv={integ['inverted_total']}/{integ['closed_total']} nm={integ['non_manifold_edges']} | "
        f"float18={integ['floating_gt_18mm']} | tmp_imgs={len(forensic['tmp_image_paths'])} host_packed={len(forensic['host_packed_paths'])}"
    )


def setup_world_and_cycles(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    try:
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = (d.type == "METAL")
        scene.cycles.device = "GPU"
    except Exception:
        scene.cycles.device = "CPU"

    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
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
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    w = bpy.data.worlds.new("VerifierWorld")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(215.0)
    sky.air_density = 1.1
    bg.inputs["Strength"].default_value = 0.25
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=320.0, location=(0.0, 0.0, -0.006))
    gp = bpy.context.active_object
    gp.name = "Verifier_Ground"
    gm = bpy.data.materials.new("Verifier_Ground_Mat")
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.35, 0.35, 0.33, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.90
    gp.data.materials.append(gm)


def aim_camera(cam_obj, loc: Vector, tgt: Vector, lens: float = 28.0):
    cam_obj.location = loc
    direction = (tgt - loc).normalized()
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 500.0


def do_render():
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    scene = bpy.context.scene
    setup_world_and_cycles(scene)

    cam_data = bpy.data.cameras.new("VerifierCam")
    cam_obj = bpy.data.objects.new("VerifierCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    shots = [
        # 1. SW T3 ground door & South portals + SE exit booth close-up
        ("r01_v_ext_01_sw_t3_door_and_booth.png", Vector((-22.0, -72.0, 2.2)), Vector((-12.5, -59.0, 2.0)), 32.0, 0.0),
        # 2. SE Exit booth close-up (verifying glass/desk/window mullions/door)
        ("r01_v_ext_02_se_exit_booth_close.png", Vector((12.0, -66.5, 1.8)), Vector((16.5, -59.5, 1.5)), 34.0, 0.0),
        # 3. Deck 3 West clear-span aisle (verifying interior brightness & dark concrete slab)
        ("r01_v_int_01_deck3_lighting_check.png", Vector((-8.8, -32.0, 6.2)), Vector((-7.2, -8.0, 6.6)), 24.0, 0.0),
        # 4. Mid-West T1 glazed stairwell (verifying open handrail turn gap, missing pickets & unbracketed standpipe)
        ("r01_v_int_02_t1_stair_handrail_gap.png", Vector((-16.2, 0.4, 7.1)), Vector((-19.2, 0.4, 6.7)), 22.0, 0.2),
        # 5. NW T2 elevator lobby (verifying blank call plate, lanterns & step edge)
        ("r01_v_int_03_t2_elevator_lobby_close.png", Vector((-14.75, 54.6, 5.55)), Vector((-14.75, 58.6, 5.40)), 26.0, 0.2),
        # 6. Bay W01 Grant St portal (verifying open stair onto drive aisle & solid-blue unmarked ADA stalls)
        ("r01_v_int_04_w01_ada_and_stair_open.png", Vector((-23.5, 53.6, 1.9)), Vector((-12.0, 53.6, 1.7)), 26.0, 0.0),
    ]

    for fname, loc, tgt, lens, exp in shots:
        aim_camera(cam_obj, loc, tgt, lens)
        scene.view_settings.exposure = exp
        scene.render.filepath = os.path.join(RENDERS_DIR, fname)
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as e:
            print(f"GPU render failed ({e}), falling back to CPU 24 spp for {fname}")
            scene.cycles.device = "CPU"
            scene.cycles.samples = 24
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    if "--audit-only" in argv:
        do_audit()
    elif "--render-only" in argv:
        do_render()
    else:
        do_audit()
        do_render()
