"""Independent second-pass geometry audit + Cycles verification renderer for
Rank 111: Lyles-Porter Hall (lyles_porter_hall) review_r02 (@verifier-2).
"""
import os
import json
import math
import hashlib
from collections import defaultdict
import bpy
from mathutils import Vector

ROOT = os.path.abspath(os.getcwd())
BID = "lyles_porter_hall"
BLEND_PATH = os.path.join(ROOT, "modular", "buildings", f"{BID}.blend")
OUT_DIR = os.path.join(ROOT, "audit", BID, "second_pass", "review_r02")
REND_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(REND_DIR, exist_ok=True)
ASSET_COL = f"Asset_{BID}"

THETA = math.radians(-0.9549)
CT, ST = math.cos(THETA), math.sin(THETA)


def uvz(u, v, z):
    return Vector((u * CT - v * ST, u * ST + v * CT, z))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def poly_2d_clip_area(poly_a, poly_b):
    def ensure_ccw(poly):
        a2 = sum(
            poly[i][0] * poly[(i + 1) % len(poly)][1]
            - poly[(i + 1) % len(poly)][0] * poly[i][1]
            for i in range(len(poly))
        )
        return list(reversed(poly)) if a2 < 0 else poly

    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def isect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / den
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    out = ensure_ccw(poly_a)
    clip = ensure_ccw(poly_b)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp = out
        out = []
        if not inp:
            return 0.0
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(isect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(isect(s, e, a, b))
            s = e
    if len(out) < 3:
        return 0.0
    a2 = sum(
        out[i][0] * out[(i + 1) % len(out)][1]
        - out[(i + 1) % len(out)][0] * out[i][1]
        for i in range(len(out))
    )
    return abs(a2) * 0.5


def run_sat_audit(mesh_objs, max_dist=0.006, min_area=0.005):
    nb = defaultdict(list)
    for o in mesh_objs:
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = o.data
        mats = [m.name if m else "NONE" for m in me.materials]
        verts_w = [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            if p.area < min_area:
                continue
            n = (nm @ p.normal).normalized()
            c = mw @ p.center
            if c.z <= 0.015 and n.z < -0.95:
                continue
            pts = [verts_w[vi] for vi in p.vertices]
            d = n.dot(pts[0])
            mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            nk = (round(n.x, 1), round(n.y, 1), round(n.z, 1))
            nb[nk].append((d, o.name, mname, n, pts, c))

    diff_pairs = []
    same_pairs = []
    seen = set()
    for nk, items in nb.items():
        if len(items) < 2:
            continue
        items.sort(key=lambda r: r[0])
        n0 = items[0][3]
        ref = Vector((0, 0, 1)) if abs(n0.z) < 0.9 else Vector((1, 0, 0))
        u_ax = n0.cross(ref).normalized()
        v_ax = n0.cross(u_ax).normalized()
        proj = []
        for d, oname, mname, n, pts, c in items:
            p2 = [(pt.dot(u_ax), pt.dot(v_ax)) for pt in pts]
            xs = [q[0] for q in p2]
            ys = [q[1] for q in p2]
            proj.append((d, min(xs), max(xs), min(ys), max(ys), p2, oname, mname, n, pts[0], c))
        for i in range(len(proj)):
            da, a0, a1, b0, b1, pa, oa, ma, na, pta, ca = proj[i]
            for j in range(i + 1, len(proj)):
                db, c0, c1, d0, d1, pb, ob, mb, nb_, ptb, cb = proj[j]
                if db - da > max_dist + 0.002:
                    break
                if c0 >= a1 - 1e-4 or a0 >= c1 - 1e-4 or d0 >= b1 - 1e-4 or b0 >= d1 - 1e-4:
                    continue
                if na.dot(nb_) < 0.998:
                    continue
                true_dist = abs((ptb - pta).dot(na))
                if true_dist > max_dist:
                    continue
                area = poly_2d_clip_area(pa, pb)
                if area >= min_area:
                    sig = (tuple(sorted([ma, mb])), round(ca.x, 2), round(ca.y, 2), round(ca.z, 2))
                    if sig in seen:
                        continue
                    seen.add(sig)
                    entry = (
                        f"{oa}[{ma}] vs {ob}[{mb}] area={area:.4f}m2 "
                        f"dist={true_dist*1000:.2f}mm @ ({ca.x:.2f},{ca.y:.2f},{ca.z:.2f}) "
                        f"n=({na.x:.2f},{na.y:.2f},{na.z:.2f})"
                    )
                    if ma != mb:
                        diff_pairs.append(entry)
                    else:
                        same_pairs.append(entry)
    return diff_pairs, same_pairs


def run_glazing_check(sc, mesh_objs):
    dg = bpy.context.evaluated_depsgraph_get()
    checked = 0
    blocked = []
    for o in mesh_objs:
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = o.data
        mats = [m.name if m else "NONE" for m in me.materials]
        verts_w = [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            mn = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            if mn != "LYLE_Glass_Exterior" or p.area < 0.05:
                continue
            pts = [verts_w[vi] for vi in p.vertices]
            n = (nm @ p.normal).normalized()
            c = sum(pts, Vector()) / len(pts)
            ref = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
            t1 = n.cross(ref).normalized()
            t2 = n.cross(t1).normalized()
            us = [(q - c).dot(t1) for q in pts]
            vs = [(q - c).dot(t2) for q in pts]
            du = 0.25 * (max(us) - min(us))
            dv = 0.25 * (max(vs) - min(vs))
            for sgn in (1.0, -1.0):
                hits = 0
                info = ""
                for su in (-1.0, 1.0):
                    for sv in (-1.0, 1.0):
                        orig = c + t1 * (su * du) + t2 * (sv * dv) + n * (sgn * 0.03)
                        ok, loc, _, fidx, hobj, _ = sc.ray_cast(dg, orig, n * sgn, distance=0.35)
                        if ok and hobj is not None and hobj.type == "MESH":
                            hm = (
                                hobj.data.materials[hobj.data.polygons[fidx].material_index].name
                                if (
                                    fidx < len(hobj.data.polygons)
                                    and hobj.data.polygons[fidx].material_index < len(hobj.data.materials)
                                )
                                else "NONE"
                            )
                            if hm not in ("LYLE_Glass_Exterior", "LYLE_Glass_Interior", "LYLE_Mullion_Champagne"):
                                hits += 1
                                info = f"{hobj.name}[{hm}] d={(loc-orig).length:.3f}m"
                if hits == 4:
                    blocked.append(f"({c.x:.2f},{c.y:.2f},{c.z:.2f}) sgn={sgn:+.0f} -> {info}")
            checked += 1
    return checked, blocked


def run_audit():
    sha = sha256_file(BLEND_PATH)
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sc = bpy.context.scene
    col = bpy.data.collections.get(ASSET_COL)
    col_objs = list(col.all_objects) if col else []
    scene_objs = list(sc.objects)
    col_set = set(col_objs)
    stray = [o.name for o in scene_objs if o not in col_set]

    mesh_objs = [o for o in col_objs if o.type == "MESH"]
    light_objs = [o for o in col_objs if o.type == "LIGHT"]
    cam_objs = [o for o in scene_objs if o.type == "CAMERA"]
    font_objs = [o.name for o in scene_objs if o.type == "FONT"]
    bad_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy or o.visible_transmission]
    packed_imgs = sorted([img.name for img in bpy.data.images if img.packed_file is not None])
    ext_imgs = [
        img.name
        for img in bpy.data.images
        if img.packed_file is None and img.name not in ("Render Result", "Viewer Node")
    ]
    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    total_verts = sum(len(o.data.vertices) for o in mesh_objs)
    total_faces = sum(len(o.data.polygons) for o in mesh_objs)
    for o in mesh_objs:
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            for k in range(3):
                mn[k] = min(mn[k], w[k])
                mx[k] = max(mx[k], w[k])

    diff_ov, same_ov = run_sat_audit(mesh_objs)
    g_cnt, g_blk = run_glazing_check(sc, mesh_objs)
    report = {
        "asset_path": f"modular/buildings/{BID}.blend",
        "asset_sha256": sha,
        "scene_name": sc.name,
        "collection_found": col is not None,
        "collection_name": ASSET_COL,
        "collection_objects": len(col_objs),
        "scene_objects": len(scene_objs),
        "stray_objects": stray,
        "mesh_objects": len(mesh_objs),
        "light_objects": len(light_objs),
        "camera_objects": len(cam_objs),
        "font_objects": font_objs,
        "bad_lights": bad_lights,
        "materials_count": len(bpy.data.materials),
        "total_verts": total_verts,
        "total_faces": total_faces,
        "packed_images": packed_imgs,
        "external_images": ext_imgs,
        "external_libraries": ext_libs,
        "bbox_min": [round(x, 4) for x in mn],
        "bbox_max": [round(x, 4) for x in mx],
        "bbox_size": [round(mx[k] - mn[k], 4) for k in range(3)],
        "visible_true_2d_sat_diff_overlaps": len(diff_ov),
        "visible_true_2d_sat_same_overlaps": len(same_ov),
        "diff_overlap_samples": diff_ov[:20],
        "same_overlap_samples": same_ov[:20],
        "ext_glass_faces_checked": g_cnt,
        "blocked_ext_glass_count": len(g_blk),
        "blocked_ext_glass_samples": g_blk[:10],
    }
    with open(os.path.join(OUT_DIR, "geometry_audit.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("LYLE_R02_AUDIT_DONE:", json.dumps(report, indent=2))
    return report


def render_suite():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 16
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = 840
    sc.render.resolution_y = 540
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    sc.view_settings.exposure = 0.0

    w = bpy.data.worlds.new("_LYLE_R02_VSKY")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.16
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(145.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=320.0, location=(0.0, 0.0, -0.02))
    gp = bpy.context.active_object
    gm = bpy.data.materials.new("_LYLE_R02_VG")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.31, 0.28, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gm)

    cd = bpy.data.cameras.new("_LYLE_R02_VCAM")
    cam = bpy.data.objects.new("_LYLE_R02_VCAM", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam

    def shoot(fname, loc_uv, tgt_uv, lens=26.0, sun_rot=145.0, exposure=0.0):
        sky.sun_rotation = math.radians(sun_rot)
        sc.view_settings.exposure = exposure
        p, t = uvz(*loc_uv), uvz(*tgt_uv)
        cam.location = p
        cam.rotation_euler = (t - p).normalized().to_track_quat("-Z", "Y").to_euler()
        cam.data.type = "PERSP"
        cam.data.lens = lens
        cam.data.clip_start = 0.08
        cam.data.clip_end = 600.0
        sc.render.filepath = os.path.abspath(os.path.join(REND_DIR, fname))
        bpy.ops.render.render(write_still=True)

    # 2 Targeted exterior fix probes (exact r01 angles!)
    shoot("ext_01_se_monument_shrubs.png", (52.0, -48.0, 2.5), (36.0, -32.0, 2.2), 34.0, 130.0)
    shoot("ext_03_east_entry_tower.png",   (64.0,  12.0, 4.2), (42.0,  10.0, 6.8), 30.0,  95.0)

    # 8 Independent 100%-native interior verification probes (ZERO added lights!)
    shoot("probe_01_atrium_l2_balcony.png", ( 10.5,  22.0,  6.40), (  9.0,  -4.0,  5.80), 20.0, 150.0, 0.12)
    shoot("probe_02_1f_nursing_exams.png",  ( 18.0, -30.0,  1.72), ( 24.0, -16.0,  1.40), 20.0, 145.0, 0.14)
    shoot("probe_03_1f_restroom_stalls.png",( 25.0,  16.0,  1.68), ( 33.5,  22.0,  1.25), 20.0, 145.0, 0.14)
    shoot("probe_04_2f_west_slhs_labs.png", (-34.0,  14.0,  6.25), (-18.0,  26.0,  5.80), 20.0, 145.0, 0.14)
    shoot("probe_05_3f_debrief_conf.png",   (-24.0,  16.0, 11.00), (-14.0,  24.0, 10.40), 20.0, 145.0, 0.14)
    shoot("probe_06_3f_atrium_bridges.png", (  9.5,  -5.0, 11.10), (  9.5,  22.0, 10.60), 20.0, 150.0, 0.12)
    shoot("probe_07_1f_fitness_close.png",  ( 28.8, -28.0,  1.72), ( 36.2, -16.0,  1.35), 22.0, 145.0, 0.14)
    shoot("probe_08_3f_iusm_sim_close.png", ( 37.0, -28.5, 11.00), ( 27.5, -22.5, 10.45), 21.0, 145.0, 0.14)
    print("LYLE_R02_VERIF_DONE")


if __name__ == "__main__":
    run_audit()
    render_suite()
