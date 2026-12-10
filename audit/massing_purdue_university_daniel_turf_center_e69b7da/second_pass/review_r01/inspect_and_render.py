import hashlib
import json
import math
import os
import time
from collections import defaultdict, deque

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_purdue_university_daniel_turf_center_e69b7da"
BLEND_PATH = f"/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/{ASSET_ID}.blend"
OUT_DIR = f"/Users/tobin/Documents/Code/Blender/PurdueMap/audit/{ASSET_ID}/second_pass/review_r01"
RENDER_DIR = os.path.join(OUT_DIR, "renders")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")

os.makedirs(RENDER_DIR, exist_ok=True)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clip_poly_2d(poly, p0, p1):
    ex, ey = p1[0] - p0[0], p1[1] - p0[1]
    out = []
    n = len(poly)
    for i in range(n):
        a = poly[i]
        b = poly[(i + 1) % n]
        da = ex * (a[1] - p0[1]) - ey * (a[0] - p0[0])
        db = ex * (b[1] - p0[1]) - ey * (b[0] - p0[0])
        if da >= -1e-9:
            out.append(a)
            if db < -1e-9:
                t = da / (da - db)
                out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
        elif db >= -1e-9:
            t = da / (da - db)
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return out


def poly_area_2d(poly):
    if len(poly) < 3:
        return 0.0
    a = 0.0
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return 0.5 * abs(a)


def ensure_ccw_2d(poly):
    a = 0.0
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return list(reversed(poly)) if a < 0 else poly


def exact_coplanar_overlap_area(polyA, polyB, normal):
    ax = Vector((1, 0, 0)) if abs(normal.x) < 0.8 else Vector((0, 1, 0))
    u = normal.cross(ax).normalized()
    v = normal.cross(u).normalized()
    o = polyA[0]
    pA = ensure_ccw_2d([((p - o).dot(u), (p - o).dot(v)) for p in polyA])
    pB = ensure_ccw_2d([((p - o).dot(u), (p - o).dot(v)) for p in polyB])
    clipped = pA
    for i in range(len(pB)):
        clipped = clip_poly_2d(clipped, pB[i], pB[(i + 1) % len(pB)])
        if len(clipped) < 3:
            return 0.0
    return poly_area_2d(clipped)


def run_forensic_audit():
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sha = sha256_file(BLEND_PATH)
    size_bytes = os.path.getsize(BLEND_PATH)

    scene = bpy.context.scene
    expected_scene = f"Building_{ASSET_ID}"
    expected_col = f"Asset_{ASSET_ID}"
    expected_root = f"AssetRoot_{ASSET_ID}"

    col_names = [c.name for c in scene.collection.children]
    root_obj = bpy.data.objects.get(expected_root)
    unparented = [o.name for o in scene.objects if o.parent is None and o.name != expected_root]
    cameras = [o.name for o in scene.objects if o.type == "CAMERA"]
    meshes = [o for o in scene.objects if o.type == "MESH"]
    lights = [o for o in scene.objects if o.type == "LIGHT"]

    # Images & portability (check BOTH img.filepath and packed_files)
    img_issues = []
    img_summary = []
    for img in bpy.data.images:
        if img.name == "Render Result":
            continue
        fp = img.filepath or ""
        packed = img.packed_file is not None
        pf_paths = [pf.filepath for pf in getattr(img, "packed_files", [])]
        has_pixels = img.size[0] > 0 and img.size[1] > 0
        portable = (fp.startswith("//") or fp == "") and all(p.startswith("//") or p == "" for p in pf_paths)
        img_summary.append({
            "name": img.name,
            "size": [img.size[0], img.size[1]],
            "packed": packed,
            "filepath": fp,
            "packed_filepaths": pf_paths,
        })
        if not packed or not has_pixels or not portable:
            img_issues.append({"name": img.name, "packed": packed, "size": list(img.size), "filepath": fp, "packed_filepaths": pf_paths})

    # Materials check
    flat_2node = []
    wave_wood = []
    obj_brick = []
    for m in bpy.data.materials:
        if not m.node_tree:
            flat_2node.append(m.name)
            continue
        nodes = m.node_tree.nodes
        types = [n.type for n in nodes]
        if len(nodes) <= 2:
            flat_2node.append(m.name)
        if "TEX_WAVE" in types:
            wave_wood.append(m.name)
        for n in nodes:
            if n.type == "TEX_BRICK":
                for inp in n.inputs:
                    if inp.name == "Vector" and inp.is_linked:
                        src = inp.links[0].from_socket
                        if src.node.type == "TEX_COORD" and src.name == "Object":
                            obj_brick.append(m.name)

    visible_lights = [l.name for l in lights if l.data.type == "AREA" and getattr(l, "visible_camera", True)]

    min_v = Vector((1e9, 1e9, 1e9))
    max_v = Vector((-1e9, -1e9, -1e9))
    total_polys = 0
    total_verts = 0
    non_manifold_edges = 0
    smooth_gt65_edges = 0
    smooth_gt65_by_mat = defaultdict(int)
    inverted_shells = 0
    inverted_samples = []
    mirrored_uvs = defaultdict(int)
    mesh_breakdown = []
    porcelain_boxes = []

    all_faces = []
    components = []

    for obj in meshes:
        mw = obj.matrix_world
        me = obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()

        total_polys += len(bm.faces)
        total_verts += len(bm.verts)
        mesh_breakdown.append({"name": obj.name, "verts": len(bm.verts), "polys": len(bm.faces), "mats": len(me.materials)})

        for e in bm.edges:
            if not e.is_manifold:
                non_manifold_edges += 1
            elif len(e.link_faces) == 2 and e.smooth:
                f0, f1 = e.link_faces[0], e.link_faces[1]
                if f0.smooth and f1.smooth:
                    ang = f0.normal.angle(f1.normal, 0.0)
                    if math.degrees(ang) > 65.0:
                        smooth_gt65_edges += 1
                        mn = me.materials[f0.material_index].name if f0.material_index < len(me.materials) and me.materials[f0.material_index] else "NONE"
                        smooth_gt65_by_mat[mn] += 1

        wverts = [mw @ v.co for v in bm.verts]
        for wv in wverts:
            min_v.x = min(min_v.x, wv.x)
            min_v.y = min(min_v.y, wv.y)
            min_v.z = min(min_v.z, wv.z)
            max_v.x = max(max_v.x, wv.x)
            max_v.y = max(max_v.y, wv.y)
            max_v.z = max(max_v.z, wv.z)

        # Mirrored UV check on image-textured materials
        uv_layer = bm.loops.layers.uv.active
        if uv_layer:
            img_mat_slots = set()
            for idx, m in enumerate(me.materials):
                if m and m.node_tree and any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes):
                    img_mat_slots.add(idx)
            if img_mat_slots:
                for f in bm.faces:
                    if f.material_index in img_mat_slots and len(f.loops) >= 3:
                        uvs = [l[uv_layer].uv for l in f.loops]
                        area2 = 0.0
                        for i in range(len(uvs)):
                            u0, v0 = uvs[i]
                            u1, v1 = uvs[(i + 1) % len(uvs)]
                            area2 += u0 * v1 - u1 * v0
                        if area2 < -1e-6:
                            mname = me.materials[f.material_index].name
                            mirrored_uvs[mname] += 1

        visited = [False] * len(bm.verts)
        comp_id = 0
        for v in bm.verts:
            if visited[v.index]:
                continue
            q = deque([v])
            visited[v.index] = True
            c_verts = []
            c_faces_set = set()
            while q:
                cur = q.popleft()
                c_verts.append(cur)
                for e in cur.link_edges:
                    o = e.other_vert(cur)
                    if not visited[o.index]:
                        visited[o.index] = True
                        q.append(o)
                for f in cur.link_faces:
                    c_faces_set.add(f)

            if not c_faces_set:
                continue

            # Shifted-origin exact signed volume check (eliminates world-coord FP cancellation)
            is_closed = True
            for f in c_faces_set:
                for e in f.edges:
                    if len(e.link_faces) != 2:
                        is_closed = False
                        break
                if not is_closed:
                    break
            vmap = {}
            local_verts = []
            cmin = Vector((1e9, 1e9, 1e9))
            cmax = Vector((-1e9, -1e9, -1e9))
            for vv in c_verts:
                wv = wverts[vv.index]
                vmap[vv.index] = len(local_verts)
                local_verts.append(wv)
                cmin.x = min(cmin.x, wv.x)
                cmin.y = min(cmin.y, wv.y)
                cmin.z = min(cmin.z, wv.z)
                cmax.x = max(cmax.x, wv.x)
                cmax.y = max(cmax.y, wv.y)
                cmax.z = max(cmax.z, wv.z)

            if is_closed:
                ref = local_verts[0]
                vol6 = 0.0
                for f in c_faces_set:
                    fv = [wverts[vv.index] - ref for vv in f.verts]
                    v0 = fv[0]
                    for i in range(1, len(fv) - 1):
                        vol6 += v0.dot(fv[i].cross(fv[i + 1]))
                if vol6 < -1e-9:
                    inverted_shells += 1
                    if len(inverted_samples) < 10:
                        inverted_samples.append({
                            "obj": obj.name, "cid": comp_id, "vol": round(vol6 / 6.0, 6),
                            "min": [round(cmin.x, 3), round(cmin.y, 3), round(cmin.z, 3)],
                        })

            # Locate restroom porcelain / subway tile regions
            f0 = next(iter(c_faces_set))
            m0 = me.materials[f0.material_index].name if f0.material_index < len(me.materials) and me.materials[f0.material_index] else ""
            if "porcelain" in m0.lower() or "subway" in m0.lower() or "toilet" in m0.lower():
                porcelain_boxes.append((m0, [round(cmin.x, 2), round(cmin.y, 2), round(cmin.z, 2)], [round(cmax.x, 2), round(cmax.y, 2), round(cmax.z, 2)]))

            local_tris = []
            for f in c_faces_set:
                fidx = [vmap[vv.index] for vv in f.verts]
                for i in range(1, len(fidx) - 1):
                    local_tris.append((fidx[0], fidx[i], fidx[i + 1]))
            bvh = BVHTree.FromPolygons(local_verts, local_tris)
            components.append({
                "obj": obj.name,
                "cid": comp_id,
                "min": cmin,
                "max": cmax,
                "verts": local_verts,
                "bvh": bvh,
            })
            comp_id += 1

        rot = mw.to_3x3().inverted_safe().transposed()
        for f in bm.faces:
            fv = [wverts[vv.index] for vv in f.verts]
            area = f.calc_area()
            if area < 0.0005:
                continue
            wn = (rot @ f.normal).normalized()
            fmin = Vector((min(p.x for p in fv), min(p.y for p in fv), min(p.z for p in fv)))
            fmax = Vector((max(p.x for p in fv), max(p.y for p in fv), max(p.z for p in fv)))
            mname = me.materials[f.material_index].name if f.material_index < len(me.materials) and me.materials[f.material_index] else ""
            all_faces.append({
                "obj": obj.name, "mat": mname, "n": wn, "d": wn.dot(fv[0]),
                "min": fmin, "max": fmax, "verts": fv, "center": sum(fv, Vector()) / len(fv),
            })
        bm.free()

    print("[PORCELAIN/SUBWAY SAMPLE]", porcelain_boxes[:12])

    all_faces.sort(key=lambda x: x["min"].x)
    sat_4mm = []
    sat_6mm = []
    nf = len(all_faces)
    for i in range(nf):
        fa = all_faces[i]
        max_x_a = fa["max"].x + 0.0065
        for j in range(i + 1, nf):
            fb = all_faces[j]
            if fb["min"].x > max_x_a:
                break
            if fb["min"].y > fa["max"].y + 0.0065 or fa["min"].y > fb["max"].y + 0.0065:
                continue
            if fb["min"].z > fa["max"].z + 0.0065 or fa["min"].z > fb["max"].z + 0.0065:
                continue
            if fa["n"].dot(fb["n"]) < 0.999:
                continue
            dist = abs(fa["n"].dot(fb["center"]) - fa["d"])
            if dist > 0.006:
                continue
            area = exact_coplanar_overlap_area(fa["verts"], fb["verts"], fa["n"])
            if area > 0.0015:
                entry = {
                    "dist_mm": round(dist * 1000.0, 2),
                    "area_cm2": round(area * 10000.0, 1),
                    "objs": [fa["obj"], fb["obj"]],
                    "mats": [fa["mat"], fb["mat"]],
                    "loc": [round(fa["center"].x, 3), round(fa["center"].y, 3), round(fa["center"].z, 3)],
                }
                sat_6mm.append(entry)
                if dist <= 0.004:
                    sat_4mm.append(entry)

    def isl_touch(cA, cB, tol):
        if (cA["max"].x + tol < cB["min"].x or cB["max"].x + tol < cA["min"].x or
            cA["max"].y + tol < cB["min"].y or cB["max"].y + tol < cA["min"].y or
            cA["max"].z + tol < cB["min"].z or cB["max"].z + tol < cA["min"].z):
            return False
        if cA["bvh"].overlap(cB["bvh"]):
            return True
        bvhB = cB["bvh"]
        for v in cA["verts"]:
            loc, norm, idx, dist = bvhB.find_nearest(v, tol)
            if loc is not None and dist <= tol:
                return True
        bvhA = cA["bvh"]
        for v in cB["verts"]:
            loc, norm, idx, dist = bvhA.find_nearest(v, tol)
            if loc is not None and dist <= tol:
                return True
        return False

    def bfs_floating(tol):
        n = len(components)
        grounded = [False] * n
        q = deque()
        for idx, c in enumerate(components):
            if c["min"].z <= 0.025:
                grounded[idx] = True
                q.append(idx)
        order = sorted(range(n), key=lambda k: components[k]["min"].x)
        adj = defaultdict(list)
        for a_pos in range(n):
            ia = order[a_pos]
            ca = components[ia]
            lim = ca["max"].x + tol
            for b_pos in range(a_pos + 1, n):
                ib = order[b_pos]
                cb = components[ib]
                if cb["min"].x > lim:
                    break
                if (ca["max"].y + tol < cb["min"].y or cb["max"].y + tol < ca["min"].y or
                    ca["max"].z + tol < cb["min"].z or cb["max"].z + tol < ca["min"].z):
                    continue
                if isl_touch(ca, cb, tol):
                    adj[ia].append(ib)
                    adj[ib].append(ia)
        while q:
            cur = q.popleft()
            for nb in adj[cur]:
                if not grounded[nb]:
                    grounded[nb] = True
                    q.append(nb)
        return [
            {"obj": components[idx]["obj"], "cid": components[idx]["cid"],
             "min": [round(components[idx]["min"].x, 3), round(components[idx]["min"].y, 3), round(components[idx]["min"].z, 3)]}
            for idx, ok in enumerate(grounded) if not ok
        ]

    floats_18 = bfs_floating(0.018)
    floats_25 = bfs_floating(0.025)

    depsgraph = bpy.context.evaluated_depsgraph_get()
    sky_leaks = []
    dirs = [
        Vector((0, 0, 1)),
        Vector((0.25, 0, 1)).normalized(),
        Vector((-0.25, 0, 1)).normalized(),
        Vector((0, 0.25, 1)).normalized(),
        Vector((0, -0.25, 1)).normalized(),
    ]
    for xi in range(18):
        x = -1407.5 + xi * (41.5 / 17.0)
        for yi in range(7):
            y = 1612.8 + yi * (13.4 / 6.0)
            origin = Vector((x, y, 1.4))
            for d in dirs:
                hit, loc, norm, idx, obj, mat = scene.ray_cast(depsgraph, origin, d, distance=25.0)
                if not hit:
                    sky_leaks.append({"origin": [round(x, 2), round(y, 2), 1.4]})
                    break

    report = {
        "asset_id": ASSET_ID,
        "blend_path": BLEND_PATH,
        "file_size_bytes": size_bytes,
        "sha256": sha,
        "scene_name": scene.name,
        "scene_ok": scene.name == expected_scene,
        "collections": col_names,
        "collection_ok": col_names == [expected_col],
        "root_name": expected_root,
        "root_exists": root_obj is not None,
        "unparented_strays": unparented,
        "cameras_in_blend": cameras,
        "mesh_count": len(meshes),
        "light_count": len(lights),
        "mesh_breakdown": mesh_breakdown,
        "bounds": {
            "x": [round(min_v.x, 4), round(max_v.x, 4)],
            "y": [round(min_v.y, 4), round(max_v.y, 4)],
            "z": [round(min_v.z, 4), round(max_v.z, 4)],
        },
        "total_verts": total_verts,
        "total_polys": total_polys,
        "image_count": len(img_summary),
        "image_issues": img_issues,
        "material_count": len(bpy.data.materials),
        "flat_2node_materials": flat_2node,
        "wave_wood_materials": wave_wood,
        "obj_brick_materials": obj_brick,
        "visible_area_lights": visible_lights,
        "non_manifold_edges": non_manifold_edges,
        "smooth_gt65_edges": smooth_gt65_edges,
        "smooth_gt65_by_mat": dict(sorted(smooth_gt65_by_mat.items(), key=lambda x: -x[1])[:12]),
        "inverted_closed_shells": inverted_shells,
        "inverted_samples": inverted_samples,
        "mirrored_uv_faces_by_mat": dict(mirrored_uvs),
        "sat_4mm_count": len(sat_4mm),
        "sat_6mm_count": len(sat_6mm),
        "component_count": len(components),
        "floating_18mm_count": len(floats_18),
        "floating_25mm_count": len(floats_25),
        "sky_leak_count": len(sky_leaks),
        "porcelain_sample_bounds": porcelain_boxes[:12],
        "audit_seconds": round(time.time() - t0, 2),
    }

    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"[AUDIT FIXED] {report['audit_seconds']}s | ROOT={root_obj is not None} NM={non_manifold_edges} INV={inverted_shells} SMOOTH65={smooth_gt65_edges} MIRROR_UV={dict(mirrored_uvs)} SAT4={len(sat_4mm)} SAT6={len(sat_6mm)} FLT18={len(floats_18)} FLT25={len(floats_25)} SKY={len(sky_leaks)}")
    return report, porcelain_boxes


def setup_render_scene():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    scene.cycles.device = "GPU"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 854
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"

    world = bpy.data.worlds.new("VerifyWorld")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.65
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(215.0)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=300.0, location=(-1386.5, 1618.7, -0.005))
    gp = bpy.context.active_object
    gp.name = "VerifyGroundPlane"
    gmat = bpy.data.materials.new("VerifyGrass")
    bsdf = gmat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.24, 0.08, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gmat)

    cam_data = bpy.data.cameras.new("VerifyCam")
    cam_obj = bpy.data.objects.new("VerifyCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj


def aim_and_render(cam_obj, name, loc, target, lens=28.0, exposure=0.0):
    scene = bpy.context.scene
    scene.view_settings.exposure = exposure
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 500.0
    out_path = os.path.join(RENDER_DIR, name)
    scene.render.filepath = out_path
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"[RENDER] {name} ({time.time() - t0:.1f}s)")


def main():
    report, porcelain_boxes = run_forensic_audit()
    cam = setup_render_scene()

    # Locate restroom X range automatically from porcelain fixtures
    px = [0.5 * (b[1][0] + b[2][0]) for b in porcelain_boxes]
    py = [0.5 * (b[1][1] + b[2][1]) for b in porcelain_boxes]
    if px:
        rx_min, rx_max = min(px), max(px)
        ry_min, ry_max = min(py), max(py)
        print(f"[RESTROOM AUTO] X=[{rx_min:.2f}, {rx_max:.2f}] Y=[{ry_min:.2f}, {ry_max:.2f}]")
        # Men's restroom is one half; pick west-most porcelain cluster
        cam_rr = (rx_min + 0.55, ry_max - 0.15, 1.38)
        tgt_rr = (rx_min + 0.25, ry_min + 0.30, 0.72)
    else:
        cam_rr = (-1395.5, 1616.5, 1.38)
        tgt_rr = (-1396.5, 1613.0, 0.72)

    probes = [
        # Extra Probe 6: Tight close-up of Lobby stepped-bevel green club armchair & USGA vitrine
        ("r01_v_int_06_lobby_ziggurat_chair.png",
         (-1385.8, 1614.8, 1.15), (-1388.4, 1614.0, 0.65), 32.0, 0.8),
        # Extra Probe 7: Inside ADA Restroom capturing square-box toilet, stall, vanity sink & P-trap
        ("r01_v_int_07_ada_restroom_closeup.png",
         cam_rr, tgt_rr, 18.0, 0.9),
    ]
    for name, loc, tgt, lens, exp in probes:
        aim_and_render(cam, name, loc, tgt, lens=lens, exposure=exp)


if __name__ == "__main__":
    main()
